"""Pose cache access. Footfall coordinates are evaluated on the heel mesh."""

import numpy as np
from pathlib import Path
import json
from maths3d import *
from meshdata import ROOT
from weather import DELAY


class Take:
    def __init__(self, filename):
        data = np.load(filename)
        self.time = data["time"]
        self.fps = round(1.0 / (self.time[1] - self.time[0]))
        self.T = data["poses"]
        self.face = data["face"]
        self.names = list(data["names"])
        self.meta = json.loads((ROOT / "joints.json").read_text(encoding="utf-8"))
        self.A = {k: np.array(v["start"]) for k, v in self.meta.items()}
        self.D = {k: np.array(v["end"]) - self.A[k] for k, v in self.meta.items()}
        self.F = len(self.T)

    def sample(self, t):
        return min(self.F - 1, max(0, round((t - DELAY) * self.fps)))

    def orient(self, k):
        return self.T[:, self.names.index(k), :, :3]

    def move(self, k, p):
        return mv(self.orient(k), p) + self.T[:, self.names.index(k), :, 3]

    def pin(self, k):
        return self.move(k, self.A[k])

    def tip(self, k):
        return self.move(k, self.A[k] + self.D[k])

    def contacts(self, m):
        sandals = m.co[m.meshes["Steps_11"]]
        hits = []
        soles = []
        for s, d in [(1.0, "L"), (-1.0, "R")]:
            r = "Foot" + d
            pts = sandals[(sandals[:, 0] * s > 0) & (sandals[:, 1] < 42.0)]
            T = self.T[:, self.names.index(r)]
            local = T[:, 1, :3] @ pts.T + T[:, 1, 3:4]
            h = local.min(axis=1)
            # Soft projected centre of the part of the sole touching the glass.
            w = np.exp(-(local - h[:, None]) * 0.186)
            pos = self.move(r, (w @ pts) / w.sum(1)[:, None])
            pos = gs(pos, 0.024 * self.fps)
            soles.append(np.column_stack([pos[:, 0], pos[:, 2], h]))
            last = -50
            for i in np.flatnonzero((h[1:] < 4.1) & (h[:-1] >= 4.1)) + 1:
                apex = np.max(h[max(0, i - round(0.29 * self.fps)) : i])
                if apex > 10.0 and i - last > 0.192 * self.fps:
                    energy = 0.51 + 0.49 * min(1.0, (apex - 10) / 82.0)
                    hits.append([i, pos[i, 0], pos[i, 2], energy])
                    last = i
        self.steps = np.array(sorted(hits)).reshape(-1, 4)
        self.soles = np.stack(soles, axis=1)

    def ripples(self, i):
        upto = self.steps[:, 0].searchsorted(i, side="right")
        recent = np.zeros((4, 4), "f")
        for s, (frame, x, z, e) in enumerate(self.steps[max(0, upto - 4) : upto]):
            recent[s] = [x, z, (i - frame) / self.fps, e]
        return recent
