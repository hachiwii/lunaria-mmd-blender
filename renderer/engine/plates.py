"""Original lettering, optical opening and music credits."""

from world import *
from PIL import Image


class Plates:
    def __init__(self, ctx, size):
        self.ctx = ctx
        self.out = Target(ctx, *size)
        self.prog = ctx.program(vertex_shader=quad_v, fragment_shader=shader("paper"))
        self.va = ctx.vertex_array(self.prog, [])
        self.title = []
        for img in ["title", "coda"]:
            im = Image.open(ROOT / "art" / (img + ".png")).convert("RGBA")
            # Mip levels contain premultiplied coverage. Fill transparent
            # padding with ivory so the thin gold keyline keeps its hue.
            a = np.array(im)
            a[a[..., 3] == 0, :3] = [255, 246, 221]
            tex = ctx.texture(im.size, 4, a)
            tex.repeat_x = tex.repeat_y = False
            tex.build_mipmaps()
            self.title.append(tex)

    def finish(self, target, t):
        opening = t < 4.155
        if not opening and t < 212.69:
            return target
        if opening:
            rise = smooth(t, 0.013, 0.574)
            o = rise * (1.0 - smooth(t, 3.392, 4.128))
            progress = -0.11 + 1.46 * smooth(t, 0.083, 1.439)
            width = 0.408 + 0.022 * smooth(t, 0.0, 3.83)
        else:
            o = smooth(t, 212.75, 213.64) * (1.0 - smooth(t, 217.66, 218.41))
            width = 0.452 + 0.017 * smooth(t, 212.64, 218.22)
            progress = 2.0
        target.color.build_mipmaps()
        self.out.fbo.use()
        self.ctx.enable_only(0)
        target.color.use(0)
        self.title[int(not opening)].use(1)
        uniforms(
            self.prog,
            dict(
                clock=t,
                screen=0,
                lettering=1,
                opacity=o,
                scale=1.0 / width,
                reveal=progress,
                outro=float(not opening),
                ending=smooth(t, 217.69, 218.56),
            ),
        )
        self.va.render(mode=gl.TRIANGLES, vertices=3)
        return self.out
