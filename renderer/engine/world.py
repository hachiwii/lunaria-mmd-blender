"""Headless scene pass shared by the dailies and the final film."""

import numpy as np, os
from pathlib import Path
from actor import gl, cv2, quad_v, mat, Target, ROOT
from camera import look
from weather import *

art = ROOT / "scene"


def shader(name):
    return (
        "#version 430\n"
        + (art / "common.glsl").read_text(encoding="utf-8")
        + "\n"
        + (art / (name + ".glsl")).read_text(encoding="utf-8")
    )


def uniforms(program, env):
    for k, v in env.items():
        if k in program:
            program[k].value = v


def view_rays(cam):
    b = np.array(
        [
            [cam.w / cam.h / cam.focal, 0.0, -cam.side * cam.w / cam.h / cam.focal],
            [0.0, 1.0 / cam.focal, -cam.lift / cam.focal],
            [0.0, 0.0, -1.0],
        ]
    )
    return cam.view[:3, :3].T @ b


def noise_tex(ctx):
    rng = np.random.default_rng(829235)
    n = 1024
    out = np.zeros((n, n, 4), "f")
    for k, s in enumerate([8, 16, 32, 64, 128, 256, 512]):
        src = rng.uniform(-0.5, 0.5, (s, s, 4)).astype("f")
        f = n // s
        r = cv2.resize(
            np.pad(src, ((2, 2), (2, 2), (0, 0)), mode="wrap"),
            (n + 4 * f, n + 4 * f),
            interpolation=cv2.INTER_CUBIC,
        )[f * 2 : -f * 2, f * 2 : -f * 2]
        out += r * np.array([0.669 * (0.678**k), 0.535 * (0.768**k), 0.689 * (0.531**k), 0.287])
    T = ctx.texture((n, n), 4, np.uint8(255 * np.clip(0.5 + out, 0, 1)))
    T.build_mipmaps()
    return T


def firmament(ctx, filename):
    src = np.memmap(filename, "u1", mode="r")
    W = round(np.sqrt(src.size / 2.0))
    H = W // 2
    assert src.size == W * H * 4
    texture = ctx.texture((W, H), 4, src)
    texture.repeat_y = False
    texture.filter = gl.LINEAR, gl.LINEAR
    return texture


def static_scene(ctx, vertex="city.vert", fragment="city"):
    return ctx.program(
        vertex_shader=(art / vertex).read_text(encoding="utf-8"), fragment_shader=shader(fragment)
    )


def visible(M, bounds):
    # Cull by individual district bounding boxes.
    a = M[3] + np.vstack([M[:3], -M[:3]])
    return (
        bounds[:, :3] @ np.minimum(a[:, :3], 0).T + bounds[:, 3:] @ np.maximum(a[:, :3], 0).T + a[:, 3]
        > 0.0
    ).all(1)


class World:
    def __init__(self, ctx, path, sky="firmament.rgba", shadow=4096):
        self.ctx = ctx
        path = Path(path)
        self.cloud = firmament(ctx, path / sky)
        self.noise = noise_tex(ctx)
        # Far plane lets the rasterizer skip sky pixels hidden behind the city.
        self.sky = ctx.program(
            vertex_shader=quad_v.replace("1.,0.,1.);", "1.,1.,1.);"), fragment_shader=shader("sky")
        )
        self.skyVA = ctx.vertex_array(self.sky, [])
        self.city = static_scene(ctx)
        data = np.load(path / "city.npz")
        self.items = data["items"]
        self.names = data["names"]
        coords = data["v"]
        faces = data["f"].reshape(-1, 3)
        flow = coords[faces[:, 0], 8] == 16
        self.falls = faces[flow].reshape(-1)
        geo = faces.copy()
        geo[flow, :] = 0
        self.vb = ctx.buffer(coords)
        self.fb = ctx.buffer(geo)
        self.blocks = ctx.vertex_array(
            self.city, [(self.vb, "3f 3f 2f f f", "p", "n", "st", "kind", "ambient")], self.fb
        )
        self.spray = ctx.vertex_array(
            self.city,
            [(self.vb, "3f 3f 2f f f", "p", "n", "st", "kind", "ambient")],
            ctx.buffer(self.falls),
        )
        self.city["ink"].write(data["palette"].astype("f").tobytes())
        self.bake_sun(shadow)

    def bake_sun(self, n):
        ctx = self.ctx
        self.smap = ctx.depth_texture((n, n))
        self.smap.compare_func = ""
        self.smap.repeat_x = self.smap.repeat_y = False
        self.smap.filter = gl.NEAREST, gl.NEAREST
        pb = ctx.program(
            vertex_shader="""#version 430
        in vec3 p;
        uniform mat4 vp;
        void main(){gl_Position=vp*vec4(p,1.);}""",
            fragment_shader="#version 430\nvoid main(){}",
        )
        va = ctx.vertex_array(pb, [(self.vb, "3f 28x", "p")], self.fb)
        sun = np.array(weather(0)["sun"])
        vp = np.diag([1.0 / 29000.0, 1.0 / 29000.0, -1.0 / 49000.0, 1.0]) @ look(
            sun * 49000.0, np.zeros(3)
        )
        vp[2, 3] -= 1.0
        pb["vp"].write(mat(vp))
        fb = ctx.framebuffer(depth_attachment=self.smap)
        fb.use()
        ctx.enable_only(gl.DEPTH_TEST)
        fb.clear(depth=1.0)
        va.render()
        self.city["solarVP"].write(mat(vp))
        self.city["shadowTex"].value = 1.0 / n
        va.release()
        fb.release()
        pb.release()

    def draw(self, dest, cam, env, showCity=True, mask=None):
        ctx = self.ctx
        dest.fbo.use()
        ctx.viewport = (0, 0, dest.w, dest.h)
        dest.fbo.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        ctx.enable_only(0)
        self.noise.use(0)
        self.cloud.use(1)
        self.smap.use(2)
        e = dict(env, atmo=1, fleck=0, sunDepth=2, eye=tuple(cam.eye))
        uniforms(self.sky, e)
        self.sky["rays"].write(mat(view_rays(cam)))
        if not showCity:
            self.skyVA.render(mode=gl.TRIANGLES, vertices=3)
            return
        ctx.enable_only(gl.DEPTH_TEST)
        vp = cam.clip(32.0, 125000.0) @ cam.view
        self.city["vp"].write(mat(vp))
        uniforms(self.city, e)
        vis = visible(vp, self.items[:, 3:])
        if mask is not None:
            vis &= mask
        for index, size in self.items[vis, :2]:
            self.blocks.render(vertices=int(size), first=int(index))
        # Fill uncovered sky only, before transparent cascades.
        ctx.depth_func = "<="
        self.skyVA.render(mode=gl.TRIANGLES, vertices=3)
        ctx.depth_func = "<"
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        dest.fbo.depth_mask = False
        self.spray.render()
        dest.fbo.depth_mask = True
        ctx.enable_only(0)


def pixels(target):
    f = target.fbo.read(components=3, alignment=1)
    return np.frombuffer(f, "u1").reshape(target.h, target.w, 3)[::-1].copy()


def context():
    import sys

    if sys.platform.startswith("linux"):
        return gl.create_context(standalone=True, backend="egl", require=430)
    return gl.create_context(standalone=True, require=430)
