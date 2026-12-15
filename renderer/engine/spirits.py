"""Two enamel butterflies that take flight from the hands in the overture."""

import numpy as np
from world import *
from stone import Stone, grid_faces, ymat, xmat, zmat
from scipy.interpolate import CubicSpline
from weather import *


def wings():
    chunks = []
    # Each lobe is lofted between its moving root and a scalloped contour.
    for s in [-1, 1]:
        for j in (0, 1):
            points = (
                [
                    [0.08, 0.04],
                    [0.381, 0.584],
                    [0.901, 0.867],
                    [1.14, 0.941],
                    [1.09, 0.723],
                    [1.04, 0.527],
                    [0.954, 0.364],
                    [0.78, 0.203],
                    [0.54, 0.045],
                    [0.044, -0.08],
                ]
                if j == 0
                else [
                    [0.036, 0.013],
                    [0.449, 0.114],
                    [0.839, 0.062],
                    [0.853, -0.13],
                    [0.76, -0.29],
                    [0.61, -0.428],
                    [0.505, -0.595],
                    [0.479, -0.767],
                    [0.385, -0.53],
                    [0.228, -0.398],
                    [0.077, -0.218],
                    [0.02, -0.031],
                ]
            )
            interp = CubicSpline(
                np.linspace(0.0, 1.0, len(points)), np.array(points), axis=0, bc_type="natural"
            )
            a = np.linspace(0.0, 1.0, 39)
            u = np.linspace(0.009, 1.0, 11)
            x, y = interp(a).T
            mask = 1.0 - 0.016 * np.sin(a * 113.0) ** 2
            grid = np.zeros((len(u), len(a), 8), "f")
            grid[:, :, 0] = s * x * u[:, None] * mask
            grid[:, :, 1] = u[:, None] * y
            grid[:, :, 2] = -0.149 * u[:, None] ** 2 + 0.036 * np.sin(11.0 * a) + j * 0.028
            grid[:, :, 3] = a
            grid[:, :, 4] = u[:, None]
            grid[:, :, 5] = s
            grid[:, :, 6] = j
            chunks.append((grid.reshape(-1, 8), grid_faces(len(u), len(a))))
    body = Stone()
    body.orb([0.0, -0.021, 0.0], [0.041, 0.315, 0.043], 1)
    body.orb([0.0, 0.243, 0.0], 0.063, 1)
    for s in (-1.0, 1.0):
        body.tube(
            [
                [0.0, 0.227, 0.0],
                [s * 0.067, 0.379, 0.014],
                [s * 0.133, 0.487, 0.051],
                [s * 0.181, 0.512, 0.08],
            ],
            [0.013, 0.012, 0.008, 0.003],
            1,
        )
        body.orb([s * 0.181, 0.512, 0.08], 0.014, 1, n=6, v=4)
    v, t = body.array()
    data = np.zeros((len(v), 8), "f")
    data[:, :3] = v[:, :3]
    data[:, 7] = 1.0
    chunks.append((data, t))
    v = []
    ind = []
    i = 0
    for a, b in chunks:
        v.append(a)
        ind.append(b + i)
        i += len(a)
    return np.ascontiguousarray(np.vstack(v), "f"), np.ascontiguousarray(np.vstack(ind), "i")


def tracks(take):
    b = phase(take.time + DELAY)
    p = take.pin("Hips")
    l, r = [gs(take.tip("Hand" + d), 0.106 * take.fps) for d in "LR"]
    events = []

    def add(pos, a, z, offset, sz, alt=0, yaw=0.0):
        fade = smooth(b, a, a + 1.4) * (1.0 - smooth(b, z - 1.36, z))
        q = np.stack([pos[:, 0], pos[:, 1], pos[:, 2], fade], axis=1)
        events.append((q, offset, sz, alt, yaw))

    # The very first pose presents two cupped hands. The later reprise
    # inverts this path and the final butterfly descends onto her palm.
    u = smooth(b, 3.77, 9.2)
    c = np.column_stack([210 + 159 * np.sin(u * 4.34) + 73 * u, 193 + 381 * u, 15 + 114 * u])
    a = mix((l + r) * 0.5 + [13, 64.0, 2.0], p + c, smooth(b, 3.55, 5.11))
    add(a, -2.0, 9.15, 1.7, 26.0, 0, 19.0)
    u = smooth(b, 193.0, 206.4)
    dp = np.column_stack(
        [
            -354.0 - 50.0 * np.sin(u * 10.46),
            102.0 + 452.0 * u + 65.0 * np.sin(9.14 * u),
            225.0 - 366.0 * u,
        ]
    )
    add(p + dp, 192.5, 206.75, 4.2, 20.0, 1, -54.0)
    k = smooth(b, 291.0, 318.0)
    for j, s in enumerate((-1.0, 1.0)):
        a = k * 8.32 + 0.34 + j * np.pi
        q = np.column_stack(
            [454 * np.cos(a), 3.0 + 429 * k + 61 * np.sin(13 * k + j), 484.0 * np.sin(a)]
        )
        add(p + q, 292.0 + 0.5 * j, 318.0, 2.1 * j, 28.0, j, 6.0)
    for j, s in enumerate((-1.0, 1.0)):
        f = smooth(b, 376.0, 382.0)
        hil = smooth(b, 382.0, 385.0)
        pos = mix(p + np.array([615.0 * s, 55, -301]), (l if j else r) + [22 * s, 63.0, 14.0], f)
        pos += np.column_stack([hil * (220 * s), hil * 194.0, -hil * 306.0])
        add(pos, 375.7, 384.0, 1.3 * j, 19.0, j, 0)
    u = smooth(b, 463.1, 471.34)
    z = np.column_stack(
        [-42.0 + 112.0 * np.sin(7.0 * u), 622.0 + 42 * np.cos(u * 11.4), u * 125.0 - 56.0]
    )
    pos = mix(p + z, r + [-14.0, 54.0, 16.0], u)
    add(pos, 462.5, 480.0, 1.1, 25.0, 0, 6.0)
    return events


class Spirits:
    def __init__(self, ctx, take):
        self.ctx = ctx
        self.p = static_scene(ctx, "wings.vert", "wings")
        v, f = wings()
        self.va = ctx.vertex_array(
            self.p, [(ctx.buffer(v), "3f 2f 3f", "pos", "st", "typeData")], ctx.buffer(f)
        )
        self.events = tracks(take)
        self.trail = ctx.program(
            vertex_shader=(art / "dust.vert").read_text(encoding="utf-8"),
            fragment_shader=shader("dust"),
        )
        self.vb = ctx.buffer(reserve=6 * 25 * 8 * 4, dynamic=True)
        self.points = ctx.vertex_array(self.trail, [(self.vb, "4f 4f", "pos", "tone")])

    def draw(self, target, cam, env, i):
        active = [e for e in self.events if e[0][i, 3] > 0.002]
        if not active:
            return
        t = env["clock"]
        ctx = self.ctx
        target.fbo.use()
        ctx.enable_only(gl.BLEND | gl.DEPTH_TEST)
        ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        target.fbo.depth_mask = False
        vp = cam.clip(32.0, 125000.0) @ cam.view
        self.p["vp"].write(mat(vp))
        stamps = []
        phase = 0
        for path, seed, r, shade, yaw in active:
            pos, fade = path[i, :3].copy(), path[i, 3]
            pos += np.array(
                [7.0 * np.cos(6.04 * t + seed), 7.8 * np.sin(8.15 * t + seed), 11.0 * np.cos(3.483 * t)]
            )
            glide = (
                ymat(0.4 * np.sin(4.18 * t + seed) + yaw * rad)
                @ zmat(0.34 * np.sin(2.82 * t + seed) - 0.16)
                @ xmat(-0.43 + 0.14 * np.cos(4.05 * t + seed))
            )
            amp = 0.564 + 0.667 * np.sin(26.5 * t + seed + 0.36 * np.sin(3.77 * t))
            self.p["swing"].value = amp
            self.p["size"].value = r
            tone = (0.31, 0.932, 1.0) if not shade else (1.0, 0.671, 0.247)
            self.p["rotor"].write(mat(glide))
            uniforms(self.p, dict(center=tuple(pos), tint=tone, fade=fade))
            self.va.render()
            stamps.append([*pos, r * 5.47, *tone, 0.57 * fade])
            for j in range(1, 25):
                idx = max(0, i - j)
                x = path[idx, :3] + np.array(
                    [8.0 * np.cos(2.4 * j + seed), 9.0 * np.sin(4.1 * j + seed) - 1.67 * j, j * 0.21]
                )
                stamps.append(
                    [
                        *x,
                        7.01 + 3.74 * np.sin(3.79 * j + seed),
                        *tone,
                        0.72 * (1.0 - j / 25.0) * min(fade, path[idx, 3]),
                    ]
                )
        self.trail["vp"].write(mat(vp))
        self.trail["scale"].value = target.h * 0.5 * cam.focal
        self.vb.write(np.array(stamps, "f"))
        ctx.enable(gl.PROGRAM_POINT_SIZE)
        self.points.render(mode=gl.POINTS, vertices=len(stamps))
        target.fbo.depth_mask = True
        ctx.enable_only(0)
