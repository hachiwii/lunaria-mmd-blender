"""Parametric masonry tools for the floating archipelago, in Y-up world space.
Store unlit mesh primitives so geometry is usable outside the film pipeline.
Profile v coordinates increase with height. Public angles are radians.
"""

from pathlib import Path
import numpy as np
from math import pi, sin, cos, sqrt
from functools import lru_cache
from enum import IntEnum
import json

# Palette in display sRGB. The dome, blue roofs and panels also use UV detail.
swatches = [
    ("Limestone", "dfccba"),
    ("Pearl", "fff3dd"),
    ("Slate", "474766"),
    ("Bronze", "ad6740"),
    ("Gold", "ffd283"),
    ("Verdigris", "268786"),
    ("Enamel", "1c7396"),
    ("Crystal", "57ddff"),
    ("Arcade", "756080"),
    ("Window", "1c3b59"),
    ("Rock", "756783"),
    ("Schist", "4d465f"),
    ("Pine", "295260"),
    ("Olive", "70a382"),
    ("Petal", "fba1b5"),
    ("Blossom", "ffcfcd"),
    ("Cascade", "9aeeff"),
    ("Light", "fff1bd"),
    ("Garnet", "8e2352"),
    ("Marble", "f6edef"),
    ("Violet", "61447a"),
    ("Copper", "ea9155"),
    ("Opaline", "aeecfa"),
    ("ArcLight", "9bf7fa"),
    ("Grass", "69a67b"),
    ("Veil", "bb85b0"),
    ("Banner", "41abc5"),
    ("Ebonite", "20223e"),
    ("Mirror", "37537d"),
    ("Mosaic", "446891"),
    ("Iris", "957eed"),
    ("DeepGold", "b79661"),
]
M = IntEnum("Material", {n: i for i, (n, c) in enumerate(swatches)})
palette = np.array([list(bytes.fromhex(c)) for n, c in swatches], dtype="f") / 255.0
tau = 2 * pi


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-7)


def ymat(q):
    c, s = cos(q), sin(q)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], "f")


def xmat(q):
    c, s = cos(q), sin(q)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], "f")


def zmat(q):
    c, s = cos(q), sin(q)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], "f")


def radial(a, r=1.0, y=0.0):
    return np.array([r * sin(a), y, r * cos(a)], "f")


@lru_cache(maxsize=256)
def grid_faces(h, w):
    i = np.arange((h - 1) * w, dtype="i").reshape(-1, w)[:, :-1].ravel()
    return (i[:, None] + np.array([0, 1, w, 1, 1 + w, w], "i")[None]).reshape(-1, 3)


class Stone:
    """Interleaved position, normal, UV, surface family and vertex ambient."""

    def __init__(self):
        self.v = []
        self.f = []
        self.count = 0

    def push(self, v, f):
        self.v.append(v)
        self.f.append(f + self.count)
        self.count += len(v)

    def array(self):
        return np.vstack(self.v).astype("f"), np.vstack(self.f).astype("i")

    def add(self, p, faces, m, uv=(0.0, 0.0), ao=1.0, n=None):
        p = np.asarray(p, dtype="f").reshape(-1, 3)
        faces = np.asarray(faces, dtype="i").reshape(-1, 3)
        vertices = np.empty((len(p), 10), "f")
        vertices[:, :3] = p
        vertices[:, 6:8] = uv
        vertices[:, 8] = m
        vertices[:, 9] = ao
        if n is None:
            points = p[faces]
            norm = unit(np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]))
            vertices = vertices[faces.reshape(-1)]
            vertices[:, 3:6] = np.repeat(norm, 3, axis=0)
            faces = np.arange(len(vertices), dtype="i").reshape(-1, 3)
        else:
            vertices[:, 3:6] = n
        self.push(vertices, faces)

    def grid(self, p, m, uv=None, ao=1.0, n=None, wrap=False, flat=False):
        p = np.asarray(p, "f")
        h, w = p.shape[:2]
        if n is None and not flat:
            a = np.gradient(p, axis=1)
            b = np.gradient(p, axis=0)
            if wrap:
                a[:, -1] = a[:, 0] = p[:, 1] - p[:, -2]
            n = unit(np.cross(a, b))
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), axis=2)
        self.add(
            p.reshape(-1, 3),
            grid_faces(h, w),
            m,
            np.asarray(uv).reshape(-1, 2),
            np.broadcast_to(ao, (h, w)).reshape(-1),
            None if n is None else n.reshape(-1, 3),
        )

    def place(self, item, at=(0, 0, 0), scale=1.0, rot=None, ao=1.0, paint=None):
        if isinstance(item, Stone):
            item = item.array()
        v, f = item
        a = v.copy()
        if np.ndim(scale):
            a[:, 3:6] = unit(a[:, 3:6] / np.asarray(scale))
        a[:, :3] *= scale
        if rot is not None:
            a[:, :3] = a[:, :3] @ rot.T
            a[:, 3:6] = a[:, 3:6] @ rot.T
        a[:, :3] += at
        a[:, 9] *= ao
        if paint:
            for k, c in paint.items():
                a[v[:, 8] == k, 8] = c
        self.push(a, f)

    def lathe(
        self, at, profile, m, n=24, cols=1.0, u0=0.0, start=0.0, turn=tau, stretch=1.0, smooth=True
    ):
        """Each layer = (absolute height, radius, optional bounce, optional v)."""
        a = np.linspace(start, start + turn, n + 1)
        r = np.array([q[1] for q in profile])[:, None]
        y = np.array([q[0] for q in profile])[:, None]
        light = np.array([q[2] if len(q) > 2 else 1.0 for q in profile])[:, None]
        if len(profile[0]) > 3:
            t = np.array([q[3] for q in profile])
        else:
            t = np.linspace(0.0, 1.0, len(profile))
        p = np.empty((len(r), n + 1, 3), "f")
        p[:, :, 0] = r * np.sin(a)
        p[:, :, 1] = y
        p[:, :, 2] = stretch * r * np.cos(a)
        uv = np.stack(np.meshgrid(np.linspace(u0, u0 + cols, n + 1), t), axis=-1)
        self.grid(p + at, m, uv, light, wrap=abs(turn - tau) < 0.0001, flat=not smooth)

    def band(self, at, y0, y1, r0, r1, m, n=24, ao=1.0, **kw):
        self.lathe(at, [(y0, r0, ao), (y1, r1, ao)], m, n, **kw)

    def tube(self, points, r, m, n=6, ao=1.0, ref=None):
        p = np.asarray(points, "f")
        axis = unit(np.gradient(p, axis=0))
        if ref is None:
            ref = np.eye(3)[np.argmin(np.max(np.abs(axis), axis=0))]
        side = unit(np.cross(ref, axis))
        front = np.cross(axis, side)
        a = np.linspace(0, tau, n + 1)
        q = side[:, None] * np.sin(a)[None, :, None] + front[:, None] * np.cos(a)[None, :, None]
        d = q * np.broadcast_to(r, len(p))[:, None, None]
        self.grid(p[:, None] + d, m, n=q, ao=ao)

    def box(self, at, dims, m, ao=1.0, rot=None):
        p = (
            np.array(
                [
                    [-1, -1, 1],
                    [1, -1, 1],
                    [-1, 1, 1],
                    [1, 1, 1],
                    [-1, -1, -1],
                    [1, -1, -1],
                    [-1, 1, -1],
                    [1, 1, -1],
                ],
                "f",
            )
            * 0.5
            * dims
        )
        if rot is not None:
            p = p @ rot.T
        idx = np.array(
            [[0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 3, 7], [4, 0, 6, 2], [2, 3, 6, 7], [4, 5, 0, 1]]
        )
        p = p[idx] + at
        n = unit(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]))
        self.add(
            p.reshape(-1, 3),
            (4 * np.arange(6)[:, None] + [0, 1, 2, 1, 3, 2]).reshape(-1, 3),
            m,
            np.tile([[0, 0], [1, 0], [0, 1], [1, 1]], (6, 1)),
            ao,
            np.repeat(n, 4, axis=0),
        )

    def orb(self, at, scale, m, n=9, v=5, ao=1.0, facets=False):
        a = np.linspace(0, tau, n + 1)
        t = np.linspace(-1.561, 1.561, v + 1)
        p = np.stack(
            [
                np.cos(t)[:, None] * np.sin(a),
                np.sin(t)[:, None] * np.ones_like(a),
                np.cos(t)[:, None] * np.cos(a),
            ],
            2,
        )
        P = p * scale + at
        self.grid(P, m, ao=ao, n=None if facets else unit(p / scale), flat=facets)

    def ring(self, at, r, wire, m, rot=None, sides=64, n=6, span=(0.0, tau)):
        t = np.linspace(*span, sides + 1)
        p = np.stack([np.sin(t) * r, t * 0, np.cos(t) * r], -1)
        ref = np.array([0.0, 1.0, 0.0])
        if rot is not None:
            p = p @ rot.T
            ref = rot @ ref
        self.tube(p + at, wire, m, n=n, ref=ref)


class City:
    def __init__(self):
        self.items = []

    def add(self, name, model, at=(0.0, 0.0, 0.0), scale=1.0, rot=None, layer=0, ao=1.0):
        block = Stone()
        block.place(model, at, scale, rot, ao)
        v, f = block.array()
        self.items.append((name, v, f, layer))

    def group(self):
        verts = []
        tris = []
        names = []
        ranges = []
        A = B = 0
        for name, v, f, layer in self.items:
            verts.append(v)
            tris.append(f.ravel() + A)
            A += len(v)
            names.append(name)
            pts = v[:, :3]
            lo = pts.min(axis=0)
            hi = pts.max(axis=0)
            ranges.append([B, f.size, layer, *lo, *hi])
            B += f.size
        return np.vstack(verts), np.concatenate(tris), np.array(names), np.array(ranges)

    def save(self, path):
        v, f, names, items = self.group()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, v=v, f=f, names=names, items=items, palette=palette)
        print(f"{len(names)} districts  {len(v):,} vertices  {len(f) // 3:,} triangles")
