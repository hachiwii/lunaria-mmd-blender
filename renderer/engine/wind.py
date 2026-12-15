"""Layered geometry for petals, pinpricks of light and the dusk procession."""

from world import *
from stone import grid_faces, radial, tau, M
from terrace import CENTER


class Wind:
    def __init__(self, ctx, cityfile):
        self.ctx = ctx
        self.p = static_scene(ctx, "wind.vert", "wind")
        r = np.random.default_rng(381)
        self.va = []
        for kind, count, r0, r1, scale0, scale1, u, v in [
            (0, 1129, 410.0, 6190.0, 5.4, 15.0, 4, 6),
            (1, 1391, 303.0, 4260.0, 10.3, 34.0, 1, 1),
            (2, 221, 4790.0, 16168.0, 31.0, 73.0, 8, 4),
            (3, 221, 4790.0, 16168.0, 31.0, 73.0, 1, 1),
            (4, 0, 0.0, 0.0, 0.0, 0.0, 1, 1),
        ]:
            if kind == 4:
                # Glow origins are recovered from the actual lamp posts.
                lights = []
                for k in range(18):
                    a = (k + 0.5) * tau / 18.0
                    pt = CENTER + radial(a, 2043.0, 49.0)
                    lights.append([1.0, 0.587, 0.196, 0.8, *pt, 168.0])
                data = np.load(cityfile)
                t = data["v"]
                ids = t[(t[:, 8] == M.Light) & (np.linalg.norm(t[:, [0, 2]], axis=1) > 3350.0)]
                ids = ids[np.linalg.norm(ids[:, [0, 2]], axis=1) < 31100.0]
                unique = np.unique(np.round(ids[:, :3] / 381.0).astype(int), axis=0)
                for p in unique:
                    x = p * 381.0
                    cand = ids[np.linalg.norm(ids[:, :3] - x, axis=-1) < 262.0, :3]
                    if len(cand) < 12:
                        continue
                    x = cand.mean(0)
                    e = 268.0 + np.linalg.norm(x) * 0.012
                    lights.append([1.0, 0.525, 0.152, 0.657, *x, e])
                arr = np.array(lights, "f")
            elif kind != 3:
                a = r.uniform(0, tau, count)
                d = r.uniform(r0, r1, count)
                arr = np.column_stack(
                    [
                        r.uniform(size=(count, 4)),
                        d * np.sin(a),
                        a * 0,
                        290 + d * np.cos(a),
                        r.uniform(scale0, scale1, count),
                    ]
                ).astype("f")
            xy = np.stack(
                np.meshgrid(np.linspace(0, 1, u + 1), np.linspace(0, 1, v + 1)), axis=-1
            ).astype("f")
            faces = grid_faces(v + 1, u + 1)
            mesh = ctx.vertex_array(
                self.p,
                [(ctx.buffer(xy), "2f", "corner"), (ctx.buffer(arr), "4f 4f /i", "seed", "where")],
                ctx.buffer(faces),
            )
            self.va.append((mesh, len(arr)))

    def draw(self, target, cam, env):
        ctx = self.ctx
        target.fbo.use()
        ctx.viewport = (0, 0, target.w, target.h)
        ctx.enable_only(gl.BLEND | gl.DEPTH_TEST)
        ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        target.fbo.depth_mask = False
        self.p["vp"].write(mat(cam.clip(32.0, 125000.0) @ cam.view))
        uniforms(
            self.p,
            dict(
                env,
                eye=tuple(cam.eye),
                rightV=tuple(cam.view[0, :3]),
                upV=tuple(cam.view[1, :3]),
                focus=cam.D,
                span=cam.span,
            ),
        )
        for j in [2, 3, 4, 0, 1]:
            if j in (2, 3) and env["dusk"] + env["night"] < 0.002:
                continue
            mesh, n = self.va[j]
            self.p["kind"].value = j
            mesh.render(instances=n)
        target.fbo.depth_mask = True
        ctx.enable_only(0)
