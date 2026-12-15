"""Short, symmetric exposure for cel animation on the 60 Hz motion cache.

The three-dimensional cloth, strands, accessories, fingers and facial shapes
are evaluated in the same sub-frame, before depth testing and inking. Use
the analytic tangent to the quadratic through adjacent 60 Hz samples.
Integrate premultiplied colour in half precision. Never mix across an edit.
"""

import numpy as np
from camera import Camera
from maths3d import smooth
from collections import OrderedDict


def interpolate(q0, q1, q2, t):
    # In a single short exposure |t|<=0.12. The midpoint has the exact
    # position, centred velocity and acceleration of the solved take.
    return q1 + (0.5 * t) * (q2 - q0 + t * (q2 - 2 * q1 + q0))


def shutter_grid(distance, fraction=0.219):
    # Keep the fine pen line readable on a quick arm sweep. Fade in a
    # narrow cosine window continuously, then subdivide it as needed.
    length = distance * fraction
    if length < 1.24:
        return [(0.0, 1.0)]
    half = min(fraction * 0.5, 3.22 / distance)
    k = min(4, max(1, int(np.floor(length * 0.5 + 0.11))))
    weights = np.arange(-k, k + 1, dtype="d") / (k + 0.43)
    times = weights * half
    exposure = 0.5 + 0.5 * np.cos(np.pi * 0.84 * weights)
    exposure *= 1.0 / exposure.sum()
    amount = 0.84 * float(smooth(length, 1.24, 2.43))
    exposure *= amount
    exposure[k] += 1.0 - amount
    order = [i for i in range(2 * k + 1) if i != k] + [k]
    if amount < 0.015:
        return [(0.0, 1.0)]
    return [(times[i], exposure[i]) for i in order]


class Shutter:
    def __init__(self, film):
        self.film = film
        self.bank = OrderedDict()
        f = film.folder / "camera.npz"
        if f.is_file():
            data = np.load(f)
            self.path = data["path"].astype("d")
            self.boundary = set(data["first"].astype(int))
        self.last = (1, 0.0)

    def state(self, key):
        if key in self.bank:
            return self.bank[key]
        f = self.film
        mesh = f.actor.mesh
        x = mesh.skin(f.take.T[key], f.take.face[key], f.details, key)
        v = x, mesh.blink, mesh.stamp
        self.bank[key] = v
        if len(self.bank) > 5:
            self.bank.popitem(last=False)
        return v

    def draw(self, index, cam, frame, light):
        f = self.film
        actor = f.actor
        mesh = actor.mesh
        A = f.take.sample((index - 1) / 60.0)
        B = f.take.sample((index + 1) / 60.0)
        a, l0, p0 = self.state(A)
        b, l1, p1 = self.state(frame)
        c, l2, p2 = self.state(B)
        self.last = (1, 0.0)
        mesh.blink = l1
        mesh.stamp = p1
        if index in self.boundary or index + 1 in self.boundary or A == B:
            return actor.draw(b, cam, light)
        pm, p, pp = self.path[index - 1 : index + 2, :10]

        def lens(row):
            return Camera(f.size, row[:3], *row[3:10])

        pa = lens(pm).project(a[::11, :3])
        pc = lens(pp).project(c[::11, :3])
        visible = np.all((pa > -12.0) & (pa < np.array(f.size) + 12.0), axis=1)
        v = (pc - pa)[visible]
        if not len(v):
            return actor.draw(b, cam, light)
        step = (v * v).sum(1)
        # Use a robust fast surface speed to avoid jumps caused by a
        # single flying vertex crossing the edge of the frame.
        speed = np.sqrt(np.partition(step, -min(len(step), 9))[-min(len(step), 9)]) * 0.5
        knots = shutter_grid(speed)
        self.last = (len(knots), float(speed))
        if len(knots) == 1:
            return actor.draw(b, cam, light)
        pix = cam.project(b[:, :3])
        window = (
            *np.maximum(0, pix.min(0).astype(int) - 7),
            *np.minimum(f.size, pix.max(0).astype(int) + 8),
        )
        tangent = (c - a) * 0.5
        curve = (a - b) + (c - b)
        for j, (t, w) in enumerate(knots):
            if t == 0.0:
                xyz = b
                camera = cam
                mesh.blink = l1
                mesh.stamp = p1
            else:
                xyz = b + np.float32(t) * (tangent + np.float32(0.5 * t) * curve)
                camera = lens(interpolate(pm, p, pp, t))
                mesh.blink = interpolate(l0, l1, l2, t)
                if p1 is not None:
                    mesh.stamp = interpolate(p0, p1, p2, np.float32(t)).astype("f")
            rect = actor.draw(xyz, camera, light, window=window, weight=w, additive=j > 0)
        return rect
