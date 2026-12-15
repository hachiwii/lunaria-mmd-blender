"""Compact accessor for the rigged model in model/Yue.glb."""

import io, struct, json, re
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def read_glb(path):
    f = open(path, "rb")
    assert f.read(4) == b"glTF"
    f.seek(12)
    n, tag = struct.unpack("<I4s", f.read(8))
    assert tag == b"JSON"
    data = json.loads(f.read(n))
    n, tag = struct.unpack("<I4s", f.read(8))
    assert tag == b"BIN\x00"
    buf = f.read(n)
    f.close()
    return data, buf


class MeshData:
    def __init__(self, path=ROOT.parent / "model/Yue.glb"):
        doc, buf = read_glb(path)

        def view(index):
            v = doc["bufferViews"][index]
            i = v.get("byteOffset", 0)
            return memoryview(buf)[i : i + v["byteLength"]]

        def read(i):
            acc = doc["accessors"][i]
            dt = {5126: "<f4", 5121: "u1", 5123: "<u2", 5125: "<u4"}[acc["componentType"]]
            shape = (
                acc["count"],
                {"SCALAR": 1, "VEC3": 3, "VEC2": 2, "VEC4": 4, "MAT4": 16}[acc["type"]],
            )
            a = np.zeros(shape, dtype=dt)
            if "bufferView" in acc:
                v = doc["bufferViews"][acc["bufferView"]]
                stride = v.get("byteStride", a.strides[0])
                a = np.ndarray(
                    shape,
                    dtype=dt,
                    buffer=view(acc["bufferView"]),
                    offset=acc.get("byteOffset", 0),
                    strides=(stride, np.dtype(dt).itemsize),
                )
            if "sparse" in acc:
                ss = acc["sparse"]
                w = ss["values"]
                ii = ss["indices"]
                indices = np.frombuffer(
                    view(ii["bufferView"]),
                    dtype={5121: "u1", 5123: "<u2", 5125: "<u4"}[ii["componentType"]],
                    count=ss["count"],
                    offset=ii.get("byteOffset", 0),
                )
                a = a.copy()
                a[indices] = np.frombuffer(
                    view(w["bufferView"]),
                    dtype=dt,
                    count=ss["count"] * shape[1],
                    offset=w.get("byteOffset", 0),
                ).reshape(len(indices), -1)
            if acc.get("normalized"):
                a = a.astype("f") / np.iinfo(dt).max
            return a

        self.textures = {
            int(im["name"][:2]): Image.open(io.BytesIO(view(im["bufferView"]))).convert("RGBA")
            for im in doc["images"]
        }
        self.names = [doc["nodes"][k]["name"] for k in doc["skins"][0]["joints"]]
        self.bone_order = [*json.loads((ROOT / "joints.json").read_text(encoding="utf-8"))]
        mark = np.array([self.bone_order.index(x) for x in self.names])
        self.meshes = {}
        coords = []
        norm = []
        joints = []
        weight = []
        materials = []
        tri = []
        start = 0
        self.morph = []
        for mesh in doc["meshes"]:
            begin = start
            for piece in mesh["primitives"]:
                att = piece["attributes"]
                ped = read(att["POSITION"]) * 400.0
                n = len(ped)
                mat = doc["materials"][piece["material"]]
                name = mat["name"]
                code = (
                    int(name[:2])
                    if name[:2].isdigit()
                    else {
                        "Sclera": 50,
                        "Iris": 51,
                        "Catchlight": 52,
                        "Lashes": 53,
                        "Brows": 54,
                        "Lips": 55,
                        "Mouth": 56,
                    }[re.split("[ |]", name)[0]]
                )
                tint = np.ones((n, 4), "f")
                if "COLOR_0" in att:
                    tint[:, :3] = read(att["COLOR_0"])[:, :3]
                factor = mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])
                tint[:, :3] *= factor[:3]
                tint[:, 3] = code
                uv = read(att["TEXCOORD_0"]) if "TEXCOORD_0" in att else np.zeros((n, 2), "f")
                materials.append(np.column_stack([ped, uv, tint]))
                if "targets" in piece:
                    self.expressions = mesh["extras"]["targetNames"]
                    self.morph.append(
                        (
                            start,
                            n,
                            np.stack(
                                [
                                    read(t["POSITION"]) * 400.0
                                    if "POSITION" in t
                                    else np.zeros_like(ped)
                                    for t in piece["targets"]
                                ]
                            ),
                        )
                    )
                coords.append(ped)
                norm.append(read(att["NORMAL"]))
                # Preserve all glTF influences at the transition between the
                # two spine bones and the new chest pairs.
                groups = sorted(int(k[7:]) for k in att if k.startswith("JOINTS_"))
                joints.append(mark[np.hstack([read(att[f"JOINTS_{i}"]) for i in groups])])
                weight.append(np.hstack([read(att[f"WEIGHTS_{i}"]) for i in groups]))
                tri.append(read(piece["indices"]).reshape(-1, 3).astype("i") + start)
                start += n
            self.meshes[mesh["name"][4:]] = slice(begin, start)
        self.co = np.vstack(coords).astype("f")
        self.norm = np.vstack(norm).astype("f")
        self.att = np.vstack(materials).astype("f")
        slots = max(x.shape[1] for x in joints)

        def stack_channels(parts, dtype):
            result = np.zeros((len(self.co), slots), dtype)
            row = 0
            for x in parts:
                result[row : row + len(x), : x.shape[1]] = x
                row += len(x)
            return result

        self.joints = stack_channels(joints, "i")
        self.weights = stack_channels(weight, "f")
        self.indices = np.vstack(tri).astype("i")
        assert np.abs(self.weights.sum(1) - 1).max() < 2.0e-6
        self.skinin = self.co.copy()
        # Raised embroidery is stitched to the skirt but backed with a
        # round piece of stiff silver thread. Recover a tangent frame per disc.
        sl = self.meshes["Moonlight_12"]
        ids = sl.start + np.flatnonzero(self.att[sl, 8] == 27)
        self.discs = ids.reshape(-1, 13)
        self.sheet = np.zeros(len(self.co), "f")
        # Identify the double-layer panels once. The actor shader only
        # projects an embroidered mark onto the material carrying it.
        for mat, groups in [(63, [1, 2, 3]), (67, [1]), (65, [2, 3])]:
            region = np.flatnonzero(self.att[sl, 8] == mat) + sl.start
            if mat == 63:
                separate = [region[:-612], region[-612:-306], region[-306:]]
            else:
                separate = np.split(region, len(groups))
            for k, g in zip(groups, separate):
                self.sheet[g] = k
        self.stamp = None
        self.disc_uv = self.att[self.discs, 3:5] * 2 - 1
        self.radius = np.linalg.norm(
            self.co[self.discs[:, 1:]] - self.co[self.discs[:, 0, None]], axis=2
        ).mean(1)
        fold = np.isin(self.att[:, 8], [63, 64, 65, 66, 67, 68])
        self.folds = self.indices[fold[self.indices[:, 0]]]
        self.flex = np.flatnonzero(fold)
        f = self.co[self.folds]
        nr = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
        self.face0 = nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 0.001)
        self.face0 = np.column_stack(
            [self.face0, np.minimum(np.sqrt(np.linalg.norm(nr, axis=1)), 24.0)]
        )

    def morphs(self, face):
        self.blink = 0.0 if face is None else float(face[0])
        if face is None:
            return self.co
        for i, n, delta in self.morph:
            self.skinin[i : i + n] = self.co[i : i + n] + np.einsum("i,inj->nj", face, delta)
        return self.skinin

    def skin(self, transform, face=None, detail=None, frame=0):
        pos = self.morphs(face)
        out = np.empty((len(pos), 6), "f")
        skin_vertices(pos, self.norm, self.joints, self.weights, transform, out)
        if detail is not None:
            detail.deform(out, frame, transform)
        restore_normals(self.folds, self.flex, self.face0, self.joints, self.weights, transform, out)
        self.stamp = None
        if hasattr(detail, "sewn"):
            pattern = detail.sewn[frame]
            centre = pattern[:, 0, :3]
            axes = self.disc_uv.transpose(0, 2, 1) @ (pattern[:, :, :3] - centre[:, None]) / 6.0
            u, diam, v = np.linalg.svd(axes, full_matrices=False)
            unit = u @ v
            self.stamp = np.empty((9, 3, 4), "f")
            self.stamp[:, 0, :3] = centre - pattern[:, 0, 3:] * 1.71
            self.stamp[:, 1:, :3] = unit / (self.radius[:, None, None] * 1.98)
            self.stamp[:, :, 3] = self.co[self.discs[:, 0]]
            # Collapse only the old decal triangles. Weave the artwork
            # onto the cloth fragments, including on wrinkled silhouettes.
            out[self.discs, :3] = centre[:, None]
            return out
        # Polar decomposition limits tangential stretch but lets the disc
        # follow the normal and curvature of the fabric.
        ids = self.discs
        pos = out[ids, :3]
        delta = pos - pos[:, :1]
        basis = self.disc_uv.transpose(0, 2, 1) @ delta / 6.0
        u, d, v = np.linalg.svd(basis, full_matrices=False)
        fix = np.clip(d, self.radius[:, None] * 0.90, self.radius[:, None] * 1.07) - d
        fix = np.minimum(fix, 6.8)
        delta2 = self.disc_uv @ (u * fix[:, None]) @ v
        n = np.cross(basis[:, 0], basis[:, 1])
        n *= np.sign(np.sum(n * out[ids[:, 0], 3:], axis=1))[:, None]
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1.0e-5)
        lift = 1.05 + 0.18 * np.maximum(0, fix.max(axis=1))
        strain = np.clip((d[:, 0] / self.radius - 1.09) / 0.84, 0.0, 1.0)
        residual = delta - self.disc_uv @ basis
        offset = delta2 - residual * (0.642 * strain[:, None, None])
        lift += 0.957 * strain
        out[ids, :3] = pos + offset + lift[:, None, None] * n[:, None, :]
        return out


from numba import njit


@njit(cache=True, fastmath=True)
def skin_vertices(p, n, bi, bw, m, out):
    for i in range(len(p)):
        x, y, z = p[i]
        a, b, c = n[i]
        for j in range(3):
            s = 0.0
            t = 0.0
            for k in range(bi.shape[1]):
                f = bw[i, k]
                if f == 0.0:
                    continue
                idx = bi[i, k]
                l = m[idx, j, 0] * f
                r = m[idx, j, 1] * f
                u = m[idx, j, 2] * f
                s += x * l + y * r + z * u + f * m[idx, j, 3]
                t += a * l + b * r + c * u
            out[i, j] = s
            out[i, j + 3] = t


@njit(cache=True, fastmath=True)
def restore_normals(tri, used, ref, bi, bw, m, out):
    """Transport smooth creases using changes of area normal from bind pose."""
    diff = np.zeros((len(out), 4), np.float32)
    for f in range(len(tri)):
        i, j, k = tri[f]
        x = out[j, 0] - out[i, 0]
        y = out[j, 1] - out[i, 1]
        z = out[j, 2] - out[i, 2]
        s = out[k, 0] - out[i, 0]
        t = out[k, 1] - out[i, 1]
        u = out[k, 2] - out[i, 2]
        a = y * u - z * t
        b = z * s - x * u
        c = x * t - y * s
        size = np.sqrt(a * a + b * b + c * c)
        if size < 0.1:
            continue
        # Account for the rest angle of the pleat relative to the base normal.
        for p in (i, j, k):
            ox = oy = oz = 0.0
            for h in range(bi.shape[1]):
                w = bw[p, h]
                if w == 0:
                    continue
                r = bi[p, h]
                ox += w * (m[r, 0, 0] * ref[f, 0] + m[r, 0, 1] * ref[f, 1] + m[r, 0, 2] * ref[f, 2])
                oy += w * (m[r, 1, 0] * ref[f, 0] + m[r, 1, 1] * ref[f, 1] + m[r, 1, 2] * ref[f, 2])
                oz += w * (m[r, 2, 0] * ref[f, 0] + m[r, 2, 1] * ref[f, 1] + m[r, 2, 2] * ref[f, 2])
            weight = ref[f, 3]
            if (ox * out[p, 3] + oy * out[p, 4] + oz * out[p, 5]) < 0:
                weight = -weight
            diff[p, 0] += (a / size - ox) * weight
            diff[p, 1] += (b / size - oy) * weight
            diff[p, 2] += (c / size - oz) * weight
            diff[p, 3] += abs(weight)
    for p in used:
        blend = 0.72 / max(0.01, diff[p, 3])
        a = out[p, 3] + blend * diff[p, 0]
        b = out[p, 4] + blend * diff[p, 1]
        c = out[p, 5] + blend * diff[p, 2]
        d = 1.0 / max(0.1, np.sqrt(a * a + b * b + c * c))
        out[p, 3] = a * d
        out[p, 4] = b * d
        out[p, 5] = c * d
