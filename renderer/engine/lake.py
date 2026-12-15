"""Reflection, moving floor jewelry, sole impulses and soft contact shadows."""

from world import *
from terrace import CENTER, RAD
from copy import copy

shadow_v = """#version 430
in vec3 pos;
out float height;
uniform vec2 pivot;
void main(){
    vec2 p=pos.xz-pivot;
    p+=pos.y*vec2(.468,.389);
    height=pos.y;
    gl_Position=vec4(p/1330.,pos.y/1110.,1.);
}"""
shadow_f = """#version 430
in float height;
out vec4 c;
void main(){
    float contact=.91*exp(-height*.00167)+.09;
    c=vec4(contact,contact,contact,1.);
}"""
mirror_v = """#version 430
in vec3 pos,nor;
out vec3 normal;
out float height;
out vec4 source;
uniform mat4 vp,feed;
void main(){
    source=feed*vec4(pos,1.);
    normal=nor;
    height=pos.y;
    gl_Position=vp*vec4(pos,1.);
}"""
mirror_f = """#version 430
in vec3 normal;
in float height;
in vec4 source;
out vec4 c;
uniform sampler2D actor;
uniform vec2 inset;
uniform vec3 ambient;
void main(){
    vec2 coord=source.xy/source.w*.5+.5;
    vec4 ref=texture(actor,clamp(coord,0.,1.)*inset);
    vec3 n=normalize(normal);
    vec3 indirect=vec3(.586,.515,.776)*(.537+.43*abs(dot(n,normalize(vec3(-.7,-.36,.51)))));
    float fade=exp(-height*.00347);
    c=vec4((ref.rgb*.89+indirect*(1.-ref.a))*(ambient*.492+.58),.96*fade);
}"""


def attribute(ctx, program, actor, dual=False):
    fmt = ("3f 3f", "pos", "nor") if dual else ("3f 12x", "pos")
    return ctx.vertex_array(program, [(actor.buffer, *fmt)], ctx.buffer(actor.mesh.indices))


class Lake:
    def __init__(self, ctx, folder, world, actor, w, h, reflection="original"):
        self.reflection = reflection
        self.ctx = ctx
        self.world = world
        self.actor = actor
        self.shadow = Target(ctx, 960, 960, True)
        self.mirror = Target(ctx, round(w * 0.433), round(h * 0.433), True)
        self.sh = ctx.program(vertex_shader=shadow_v, fragment_shader=shadow_f)
        self.sp = ctx.program(vertex_shader=mirror_v, fragment_shader=mirror_f)
        self.va_sh = attribute(ctx, self.sh, actor)
        self.va_sp = attribute(ctx, self.sp, actor, True)
        source = shader("lake")
        if reflection == "clear":
            source = source.replace("#version 430", "#version 430\n#define CLEAR_MIRROR", 1)
            # Reuse immutable meshes, programs, textures and current pose. Private
            # colour / depth targets avoid changing the main exposure.
            self.under = copy(actor)
            self.under.ss = 1.5
            self.under.stage = None
            # Keep the sampling grid identical for a single frame and a sequence.
            self.under.ensure(round(w * self.under.ss), round(h * self.under.ss))
        self.glass = ctx.program(vertex_shader=quad_v, fragment_shader=source)
        self.full = ctx.vertex_array(self.glass, [])
        self.plate = firmament_sq(ctx, Path(folder) / "inlay.rgba")
        self.plate.build_mipmaps()
        self.plate.anisotropy = 4.0
        self.sh["pivot"].value = tuple(CENTER[[0, 2]])

    def borrow_colour(self, cam, refl, env):
        ctx = self.ctx
        # Draw a reflected duplicate with colour borrowed from the shaded hero pass.
        self.actor.painted.color.use(0)
        x, y, w, h = self.actor.rect
        drop = x, cam.h - y - h, w, h
        self.sp["feed"].write(mat(cam.crop(drop)))
        self.sp["vp"].write(mat(cam.clip(32.0, 125000.0) @ refl.view))
        self.sp["actor"].value = 0
        self.sp["inset"].value = (
            self.actor.region[2] / self.actor.painted.w,
            self.actor.region[3] / self.actor.painted.h,
        )
        self.sp["ambient"].value = env["keyTint"]
        ctx.enable_only(gl.DEPTH_TEST | gl.BLEND)
        ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.va_sp.render()

    def paint_mirror(self, cam, refl, env):
        """Re-shade visible geometry from below the water plane with correct occlusion."""
        g = self.glass
        actor = self.under
        pose = self.actor.pose
        refl.target = cam.target * [1.0, -1.0, 1.0]
        pix = refl.project(pose[:, :3])
        lo = np.maximum(0, pix.min(axis=0).astype(int) - 7)
        hi = np.minimum((cam.w, cam.h), pix.max(axis=0).astype(int) + 8)
        g["mirrorVisible"].value = int(np.all(hi > lo))
        if np.any(hi <= lo):
            return
        # Keep the key and rim fixed in the world. Reflection reverses winding.
        light = lighting(env, cam)
        rotate = refl.view[:3, :3] @ cam.view[:3, :3].T
        for key in ("keyL", "rimL"):
            light[key] = tuple(rotate @ light[key])
        actor.painted.fbo.use()
        actor.painted.fbo.clear(0, 0, 0, 0)
        winding = self.ctx.front_face
        self.ctx.front_face = "cw" if winding == "ccw" else "ccw"
        try:
            x, y, w, h = actor.draw(pose, refl, light, window=(*lo, *hi))
        finally:
            self.ctx.front_face = winding
        actor.painted.color.build_mipmaps()
        actor.painted.color.use(4)
        actor.stage.depth.use(5)
        g["mirrorInk"].value = 4
        g["mirrorZ"].value = 5
        g["mirrorRect"].value = x / cam.w, (cam.h - y - h) / cam.h, w / cam.w, h / cam.h
        g["mirrorScale"].value = (actor.region[2] / actor.painted.w, actor.region[3] / actor.painted.h)
        g["mirrorFocus"].value = cam.D

    def draw(self, target, cam, env, soles, impacts, mask=None):
        ctx = self.ctx
        # The reflecting disc never appears above the horizon.
        if cam.eye[1] <= 0:
            return
        horizon = view_rays(cam)[1]
        if horizon[2] - abs(horizon[0]) - abs(horizon[1]) >= 0.0:
            return
        clip = cam.clip(32.0, 125000.0) @ cam.view
        sides = clip[3] + np.vstack([clip[:3], -clip[:3]])
        if np.any(sides @ np.r_[CENTER, 1.0] + RAD * np.linalg.norm(sides[:, [0, 2]], axis=1) < 0.0):
            return
        self.shadow.fbo.use()
        self.shadow.fbo.clear(0, 0, 0, 1, depth=1.0)
        ctx.enable_only(gl.DEPTH_TEST)
        self.va_sh.render()
        self.shadow.color.build_mipmaps()
        refl = copy(cam)
        refl.view = cam.view @ np.diag([1.0, -1.0, 1.0, 1.0])
        refl.eye = cam.eye * [1.0, -1.0, 1.0]
        self.world.draw(
            self.mirror,
            refl,
            env,
            mask=(self.world.items[:, 2] != 1) & mask
            if mask is not None
            else (self.world.items[:, 2] != 1),
        )
        if self.reflection == "original":
            self.borrow_colour(cam, refl, env)
        elif self.reflection == "clear":
            self.paint_mirror(cam, refl, env)
        self.mirror.color.build_mipmaps()
        target.fbo.use()
        ctx.viewport = (0, 0, target.w, target.h)
        ctx.enable_only(gl.DEPTH_TEST)
        self.world.noise.use(0)
        self.plate.use(1)
        self.shadow.color.use(2)
        self.mirror.color.use(3)
        g = self.glass
        uniforms(
            g,
            dict(
                env,
                eye=tuple(cam.eye),
                fleck=0,
                inlay=1,
                darkMat=2,
                mapRefl=3,
                pivot=tuple(CENTER[[0, 2]]),
                radius=RAD,
            ),
        )
        g["rays"].write(mat(view_rays(cam)))
        g["vp"].write(mat(cam.clip(32.0, 125000.0) @ cam.view))
        g["soles"].write(np.ascontiguousarray(soles, "f").tobytes())
        g["impacts"].write(np.ascontiguousarray(impacts, "f").tobytes())
        self.full.render(mode=gl.TRIANGLES, vertices=3)
        ctx.enable_only(0)


def firmament_sq(ctx, path):
    raw = np.memmap(path, "u1", mode="r")
    n = round(np.sqrt(len(raw) / 4))
    return ctx.texture((n, n), 4, raw)
