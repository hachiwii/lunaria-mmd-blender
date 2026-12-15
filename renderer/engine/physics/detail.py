"""Apply cached material-space displacement before recomputing surface normals."""

from pathlib import Path
from numba import njit
import numpy as np


@njit(cache=True, fastmath=True)
def strands(xyz, idx, k, w, state):
    for ii in range(len(idx)):
        j = idx[ii]
        a = k[ii]
        u = w[ii]
        v = 1.0 - u
        x = xyz[j, 0] - (state[a, 0] * v + state[a + 1, 0] * u)
        y = xyz[j, 1] - (state[a, 1] * v + state[a + 1, 1] * u)
        z = xyz[j, 2] - (state[a, 2] * v + state[a + 1, 2] * u)
        i = state[a, 6] * v + state[a + 1, 6] * u
        l = state[a, 7] * v + state[a + 1, 7] * u
        m = state[a, 8] * v + state[a + 1, 8] * u
        r = np.sqrt(i * i + l * l + m * m + 1.0e-12)
        s = np.sin(r) / r
        c = (1.0 - np.cos(r)) / (r * r)
        A = l * z - m * y
        B = m * x - i * z
        C = i * y - l * x
        xyz[j, 0] += state[a, 3] * v + state[a + 1, 3] * u + s * A + c * (l * C - m * B)
        xyz[j, 1] += state[a, 4] * v + state[a + 1, 4] * u + s * B + c * (m * A - i * C)
        xyz[j, 2] += state[a, 5] * v + state[a + 1, 5] * u + s * C + c * (i * B - l * A)
        if xyz.shape[1] < 6:
            continue
        x = xyz[j, 3]
        y = xyz[j, 4]
        z = xyz[j, 5]
        A = l * z - m * y
        B = m * x - i * z
        C = i * y - l * x
        xyz[j, 3] += s * A + c * (l * C - m * B)
        xyz[j, 4] += s * B + c * (m * A - i * C)
        xyz[j, 5] += s * C + c * (i * B - l * A)


class Cache:
    def __init__(self, path, m):
        p = Path(path)
        self.m = m
        self.f = None
        self.silk = []
        if (p / "fibres.npy").is_file():
            self.f = np.load(p / "fibres.npy", mmap_mode="r")
            m0 = np.load(p / "fibres-map.npz")
            self.fx = m0["id"], m0["j"], m0["w"]
            if (p / "fibre-fit.npy").is_file():
                self.flocks = np.load(p / "fibre-fit.npy", mmap_mode="r")
                self.row = np.load(p / "fibre-row.npy")
        if (p / "chain.npy").is_file():
            self.chain = np.load(p / "chain.npy", mmap_mode="r")
            self.chain_ix = m.meshes["Court dress_13"]
        if (p / "sewn.npy").is_file():
            self.sewn = np.load(p / "sewn.npy", mmap_mode="r")
        for fname in sorted(p.glob("woven-*.npz")):
            src = fname.with_suffix(".npy")
            if not src.exists():
                continue
            d = np.load(fname)
            self.silk.append((d["ids"], int(d["start"]), np.load(src, mmap_mode="r")))

    def deform(self, v, frame, T):
        if self.f is not None:
            strands(v, *self.fx, self.f[frame])
        if hasattr(self, "flocks"):
            v[self.fx[0], :3] += self.flocks[frame, self.row]
        for i, offset, stream in self.silk:
            if offset <= frame < offset + len(stream):
                v[i, :3] += stream[frame - offset].astype("f")
        if hasattr(self, "chain"):
            v[self.chain_ix, :3] += self.chain[frame].astype("f")
        return v
