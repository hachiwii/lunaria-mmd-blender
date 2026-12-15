"""Read the dance channels of a VMD 0002, interpolating the four Bezier curves.
Coordinate space is right-handed, +Y up, +Z out of the picture towards camera.
"""

import struct
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation


def slerp(q0, q1, t):
    dot = (q0 * q1).sum(-1)
    q1 = np.where(dot[..., None] < 0, -q1, q1)
    theta = np.arccos(np.minimum(1 - 1e-15, np.abs(dot)))
    a = np.sin((1.0 - t) * theta)
    b = np.sin(t * theta)
    res = q0 * a[..., None] + q1 * b[..., None]
    return res / np.maximum(1e-15, np.linalg.norm(res, axis=-1, keepdims=True))


def interpolate(curves, t):
    ctrl = curves.astype("float64").reshape((-1, 4, 4)) / 127.0
    x, y, u, v = [ctrl[:, i, :] for i in range(4)]
    a = np.zeros_like(x)
    b = np.ones_like(x)
    for _ in range(15):
        m = (a + b) * 0.5
        r = 1.0 - m
        low = (3 * r * r * x + 3 * r * m * u + m * m) * m < t
        a = np.where(low, m, a)
        b = np.where(low, b, m)
    val = m * (3 * r * r * y + 3 * r * m * v + m * m)
    return np.where(((x == y) & (u == v)) | (t <= 0) | (t >= 1), t, val)


class Vmd:
    def __init__(self, path):
        self.bones = defaultdict(dict)
        self.morphs = defaultdict(dict)
        with open(path, "rb") as f:

            def text(n):
                return f.read(n).split(b"\0", 1)[0].decode("cp932", errors="replace")

            def number():
                return struct.unpack("<I", f.read(4))[0]

            if text(30) != "Vocaloid Motion Data 0002":
                raise ValueError("Expected MMD VMD, version 0002")
            self.label = text(20)
            self.keycount = number()
            for i in range(self.keycount):
                name = text(15)
                t = number()
                self.bones[name][t] = (
                    struct.unpack("<7f", f.read(28)),
                    np.frombuffer(f.read(64), np.uint8, count=16),
                )
            self.morphcount = number()
            for i in range(self.morphcount):
                name = text(15)
                t = number()
                self.morphs[name][t] = struct.unpack("<f", f.read(4))[0]
        self.end = max(max(s) for s in self.bones.values())

    def pose(self, key, frames):
        s = self.bones.get(key)
        if not s:
            return np.zeros((len(frames), 3)), np.repeat(np.eye(3)[None], len(frames), axis=0)
        f = np.array(sorted(s))
        lo = np.clip(np.searchsorted(f, frames, side="right") - 1, 0, len(s) - 1)
        hi = np.minimum(lo + 1, len(s) - 1)
        t = np.clip((frames - f[lo]) / np.maximum(1, f[hi] - f[lo]), 0.0, 1.0)
        val = np.array([s[a][0] for a in f], np.float64)
        ctrl = np.array([s[a][1] for a in f])
        w = interpolate(ctrl[hi], t[:, None])
        p = val[lo, :3] * (1.0 - w[:, :3]) + val[hi, :3] * w[:, :3]
        p[:, 2] *= -1
        q = slerp(val[lo, 3:], val[hi, 3:], w[:, 3])
        q[:, :2] *= -1
        return p, Rotation.from_quat(q).as_matrix()

    def morph(self, key, frames):
        keys = self.morphs.get(key, {0: 0.0})
        f = sorted(keys)
        return np.interp(frames, f, [keys[t] for t in f])
