from world import *
from actor import Actor
from lake import Lake
from track import Take
from wind import Wind
from optics import Optics
from plates import Plates
from spirits import Spirits
from shutter import Shutter


class Film:
    def __init__(
        self,
        folder,
        source="dance60.npz",
        size=(1920, 1080),
        ss=1.8,
        shadow=4096,
        reflection="original",
        chest_scale=1.5,
        chest_profile="damped",
    ):
        self.folder = Path(folder)
        self.size = size
        self.ctx = ctx = context()
        self.actor = Actor(ctx, ss)
        self.take = Take(self.folder / source, chest_scale=chest_scale, chest_profile=chest_profile)
        self.take.contacts(self.actor.mesh)
        self.details = None
        if (self.folder / "fibres.npy").is_file() or any(self.folder.glob("woven-*.npz")):
            from physics.detail import Cache

            self.details = Cache(self.folder, self.actor.mesh)
        self.shutter = Shutter(self)
        self.scene = World(ctx, folder, shadow=shadow)
        self.wind = Wind(ctx, self.folder / "city.npz")
        self.spirits = Spirits(ctx, self.take)
        self.stage = Target(ctx, *size, True)
        self.shot = Target(ctx, *size)
        self.lake = Lake(ctx, folder, self.scene, self.actor, *size, reflection=reflection)
        self.optics = Optics(ctx, size)
        self.plates = Plates(ctx, size)
        self.lens = ctx.program(vertex_shader=quad_v, fragment_shader=shader("lens"))
        self.quad = ctx.vertex_array(self.lens, [])

    def expose(self, cam, t, frame=None, blur=None, env=None, grade=1.0, mask=None, index=None):
        ctx = self.ctx
        take = self.take
        if frame is None:
            frame = take.sample(t)
        if env is None:
            env = weather(t)
        if index is not None and self.shutter is not None:
            rect = self.shutter.draw(index, cam, frame, lighting(env, cam))
        else:
            xyz = self.actor.mesh.skin(take.T[frame], take.face[frame], self.details, frame)
            rect = self.actor.draw(xyz, cam, lighting(env, cam))
        self.scene.draw(self.stage, cam, env, mask=mask)
        self.lake.draw(self.stage, cam, env, take.soles[frame], take.ripples(frame), mask=mask)
        self.wind.draw(self.stage, cam, env)
        self.spirits.draw(self.stage, cam, env, frame)
        self.stage.color.build_mipmaps()
        self.shot.fbo.use()
        ctx.viewport = (0, 0, *self.size)
        ctx.enable_only(0)
        x, y, w, h = rect
        self.stage.color.use(0)
        self.actor.painted.color.use(1)
        self.stage.depth.use(2)
        strength = (3.25 * (1000.0 / cam.span) ** 1.22) * (self.size[1] / 1080.0)
        strength = min(24.0, strength) if blur is None else blur
        lens = dict(
            env,
            background=0,
            hero=1,
            depths=2,
            focus=cam.D,
            ss=self.actor.ss,
            blur=strength,
            grade=grade,
            pix=(1.0 / cam.w, 1.0 / cam.h),
            org=(x / cam.w, (cam.h - y - h) / cam.h),
            area=(cam.w / w, cam.h / h),
            inset=(
                self.actor.region[2] / self.actor.painted.w,
                self.actor.region[3] / self.actor.painted.h,
            ),
        )
        uniforms(self.lens, lens)
        self.quad.render(mode=gl.TRIANGLES, vertices=3)
        return self.optics.develop(self.shot, cam, env)

    def render(self, *a, **kwargs):
        return pixels(self.expose(*a, **kwargs))

    def scripted(self, index, cam):
        t = index / 60.0
        target = self.expose(cam, t, index=index)
        return pixels(self.plates.finish(target, t))
