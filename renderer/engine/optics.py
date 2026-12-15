"""Highlight rolloff and large-radius lens scatter."""

from world import *


class Optics:
    def __init__(self, ctx, size):
        self.ctx = ctx
        self.lamp = Target(ctx, round(size[0] / 3), round(size[1] / 3))
        self.out = Target(ctx, *size)
        self.hi = ctx.program(vertex_shader=quad_v, fragment_shader=shader("bloom"))
        self.a = ctx.vertex_array(self.hi, [])
        self.curve = ctx.program(vertex_shader=quad_v, fragment_shader=shader("finish"))
        self.b = ctx.vertex_array(self.curve, [])
        # The shortest scattering lobe already spans six sensor pixels.
        # Gather on the bright pass's native grid, retaining half floats.
        self.scatter = ctx.texture((self.lamp.w, self.lamp.h), 4, dtype="f2")
        self.scatter.repeat_x = self.scatter.repeat_y = False
        self.sfbo = ctx.framebuffer([self.scatter])
        self.sh = ctx.program(vertex_shader=quad_v, fragment_shader=shader("scatter"))
        self.sg = ctx.vertex_array(self.sh, [])

    def develop(self, src, cam, env, brightness=1.0):
        self.lamp.fbo.use()
        self.ctx.enable_only(0)
        src.color.use(0)
        self.hi["imageColor"].value = 0
        self.hi["dx"].value = (1.0 / src.w, 1.0 / src.h)
        self.a.render(mode=gl.TRIANGLES, vertices=3)
        self.lamp.color.build_mipmaps()
        self.sfbo.use()
        self.lamp.color.use(0)
        self.sh["flare"].value = 0
        self.sg.render(mode=gl.TRIANGLES, vertices=3)
        self.out.fbo.use()
        p = cam.view[:3, :3] @ np.array([-0.337, 0.114 - 0.072 * env["dusk"], -1.0])
        d = max(0.01, -p[2])
        spot = (
            0.5 + 0.5 * (cam.side + p[0] * cam.focal / d * cam.h / cam.w),
            0.5 + 0.5 * (cam.lift + p[1] * cam.focal / d),
        )
        veil = (1.0 - env["night"]) * smooth(d, 0.50, 0.832)
        src.color.use(0)
        self.scatter.use(1)
        uniforms(
            self.curve, dict(env, brightness=brightness, imageColor=0, flare=1, sunSpot=spot, veil=veil)
        )
        self.b.render(mode=gl.TRIANGLES, vertices=3)
        return self.out
