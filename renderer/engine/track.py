"""Pose cache access. Footfall coordinates are evaluated on the heel mesh."""

import numpy as np
from pathlib import Path
import json
from maths3d import *
from meshdata import ROOT
from weather import DELAY


class Take:
    def __init__(self, filename, chest_scale=1.5, chest_profile="damped"):
        data = np.load(filename)
        self.time = data["time"]
        self.fps = round(1.0 / (self.time[1] - self.time[0]))
        self.T = data["poses"]
        self.face = data["face"]
        self.names = list(data["names"])
        self.meta = json.loads((ROOT / "joints.json").read_text(encoding="utf-8"))
        # The new motion was solved and contact-tested at 150% amplitude.
        # Keep that displacement exactly at the default setting.
        profiles = {"damped": ("chest-damped.npy", 1.5), "original": ("chest.npy", 1.0)}
        if chest_profile not in profiles:
            raise ValueError(f"Unknown chest profile: {chest_profile}")
        asset, reference_scale = profiles[chest_profile]
        self._add_chest_motion(Path(filename).with_name(asset), chest_scale / reference_scale)
        self.A = {k: np.array(v["start"]) for k, v in self.meta.items()}
        self.D = {k: np.array(v["end"]) - self.A[k] for k, v in self.meta.items()}
        self.F = len(self.T)

    def _add_chest_motion(self, path, scale):
        """Extend the take with paired deformers without rewriting the original dance."""
        extra = [name for name in self.meta if name not in self.names]
        if not extra:
            return
        expected = ["ChestSpring.L", "ChestSpring.R", "ChestSupport.L", "ChestSupport.R"]
        if extra != expected:
            raise ValueError(f"Unexpected joints missing from the take: {extra}")
        offset = np.load(path, allow_pickle=False)
        if offset.shape != (len(self.T), 2, 3) or not np.isfinite(offset).all():
            raise ValueError("Chest motion must have one 3D vector per side and pose.")
        # Skinning matrices already include the inverse bind. The new bones inherit
        # their parent's rotation and add the same world-space translation per side.
        parents = [self.names.index(self.meta[name]["parent"]) for name in extra]
        spring = self.T[:, parents].copy()
        if not np.isfinite(scale) or scale < 0:
            raise ValueError("Chest scale must be finite and nonnegative.")
        # Scale only the secondary displacement, never the inherited movement.
        spring[..., 3] += scale * offset[:, [0, 1, 0, 1]]
        self.T = np.concatenate((self.T, spring), axis=1)
        self.names.extend(extra)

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
