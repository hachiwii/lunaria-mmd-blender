"""The camera negative. Cut numbers refer to musical beats at 131 bpm.

W  geography      F  complete figure    M  medium     H  hand phrase
C  portrait       X  eye detail         D  shoes      R  reverse
Ranges are interpolated within the shot. All cameras run in world space.
"""

from dataclasses import dataclass
from track import Take
from camera import Camera
from weather import *
from pathlib import Path
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from scipy.interpolate import CubicSpline
from meshdata import MeshData
import json

FPS = 60
LAST = 13116


def at(b):
    return round((IMPACT + b * BEAT) * FPS)


@dataclass
class Shot:
    beat: float
    frame: str
    az: object
    elev: object
    span: object
    fov: object = 27.0
    slide: object = 0.0
    roll: object = 0.0
    ease: float = 0.62
    pitch: float = 0.0


def cuts():
    S = Shot
    return [
        # Sun Gate. Reserve the left third of the first plate for the ink title.
        S(
            -IMPACT / BEAT,
            "W",
            (34, 11),
            (14, 3.8),
            (1685, 1102),
            (44, 31),
            (0.364, 0.297),
            (-1.5, 0.0),
            0.75,
        ),
        S(9, "C", (-39, -6), (6.0, 1.6), (477, 303), 24, (-0.109, 0.078), (2.0, -1.1)),
        S(17, "F", (41, 6), (1.0, 7.0), (1030, 1114), 28.0, (0.17, -0.046), (-2.3, 1.6)),
        S(25, "R", (-28, -5), (23.0, 4.0), (1120, 1028), 34.0, (-0.133, 0), (-2.3, 0.0)),
        S(31, "H", (4, 0), (0.7, -1.0), (539, 402), 24),
        # First airborne accent on 37. Allow the complete crossing step to play.
        S(
            36.5,
            "F",
            (1, -8),
            (-1.2, 4.0),
            (1131, 1000),
            (31.0, 25.0),
            (0.0, -0.037),
            (0.4, -0.7),
            0.42,
        ),
        S(48.5, "F", (29, 11), (8.0, -1.1), (1020, 995), 29.0, (0.08, -0.033), (2.2, -1.2)),
        S(54, "R", (-21, -49), (14.0, 26.0), (1014, 1152), 35.0, (-0.04, 0.148), (-1.0, 3.0)),
        S(60, "M", (-34, 4), (5.0, 1.0), (825, 631), 27.0, (-0.166, 0.09), (-2.4, 1.0)),
        S(67, "F", (13, 4), (6.0, 1.6), (1139, 978), 26.0),
        # First verse. A singing close-up, a lifted wrist, then the heel rhythm.
        S(70, "C", (1, 36), (1.3, 4.3), (311, 427), 23.8, (-0.106, 0.058), (-0.5, 1.6)),
        S(76, "F", (51, 19), (8.0, -0.65), (1078, 999), 30.0, (-0.07, 0.028), (1.7, -1.1)),
        S(83, "D", (-54, -18), (6, 5), (485, 421), 24.0, (0.108, 0.009), 1.35),
        S(87, "F", (-13, 8), (1.0, 6.1), (997, 1095), 28.0, 0.014, (-1.1, 0.84)),
        S(92, "H", (29, -1), (6.0, 1.9), (539, 442), 25.0, (0.12, -0.067), (1.64, -1.0)),
        S(97, "F", (-27, -3), (14.0, 1.3), (1145, 996), 31.0, (0.152, -0.13), (2.1, 0.0)),
        S(105, "M", (-3, 24), (1.0, 5.0), (731, 774), 24.0, (-0.17, 0.046), (-1.3, 1.1)),
        S(111.5, "C", (12, -7), (2.0, 5.2), (342, 277), 22.0, (0.157, 0.038), (-2.0, 0.71)),
        S(117, "F", (-38, 22), (23.0, 6.0), (1231, 1025), (39.0, 31.0), (-0.071, 0.123), (2.84, -1.0)),
        S(125, "H", (4, 11), (-1.0, 3.0), (595, 554), 26.0, 0.009, (-2.5, -0.66)),
        # Copper light and the fan.
        S(129, "F", (-12, 9), (6.0, 1.2), (1005, 1069), 28.0, (-0.052, 0.061), (-1.0, 0.7)),
        S(137, "C", (-8, -49), (1.0, 8.0), (479, 317), 22.5, (-0.114, 0.048), (0.6, -2.3)),
        S(145, "F", (10, 38), (1.0, 5.6), (1059, 992), 29.0, (0.062, -0.06), (-1.2, 2.4)),
        S(153, "M", (19, -18), (10.0, -1.0), (674, 852), 28.0, (0.145, -0.163), (2.11, -2.46)),
        S(160.5, "F", (-2, 4), (2.4, 1.0), (1130, 1027), 26.0, 0.0, 0.0),
        S(166, "F", (22, -17), (3.0, 8.0), (1008, 1094), 32.0, (0.088, -0.06), (0.96, -1.0), 0.52),
        S(178, "M", (-28, -53), (-0.4, 4.5), (773, 678), 27.0, (-0.107, 0.13), (-2.1, 1.3)),
        S(184, "R", (-47, 7), (28.0, 6.0), (1150, 988), 36.0, (0.12, 0.027), (3.4, -0.58)),
        # The slow second entrance. Camera follows the sung arachne-like gestures.
        S(193, "F", (-17, -72), (2.8, 9.7), (1002, 1098), 29.0, (0.146, -0.138), (-1.28, 2.5)),
        S(200, "C", (-115, -74), (5.0, -0.2), (396, 356), 23.0, (-0.124, 0.064), (2.1, -0.59)),
        S(207, "F", (-45, 9), (19.0, 4.0), (1175, 1056), (38.0, 26.0), (0.04, -0.09), (1.42, -1.1)),
        S(217, "H", (10, -20), (2.0, 7.0), (589, 445), 24.0, (0.087, -0.13), (0.7, -2.0)),
        S(224, "F", (-17, 14), (6.0, 1.0), (1091, 988), 27.0, 0.0, (1.26, -1.43)),
        S(231, "D", (11, -12), (6.0, 8.0), (435, 487), 25.0, (-0.05, 0.136), (-1.1, 2.7)),
        S(235, "M", (-27, 4), (3.0, 1.0), (883, 729), 28.0, (0.121, -0.113), (1.94, -0.46)),
        S(241, "C", (9, 4), (4.0, 2.2), (350, 288), 22.0, (0.153, -0.004), (2.0, -0.76)),
        S(245, "F", (32, 9), (1.0, 5.0), (996, 1142), 27.0, (-0.119, 0.033), (-1.2, 1.23)),
        S(253, "H", (3, 8), (1.0, 4.0), (602, 506), 23.0, -0.064, (1.2, -0.3)),
        # Lanterns. This repeat takes the other side of the stage.
        S(257, "F", (27, -12), (16.0, 1.0), (1175, 998), 32.0, (-0.052, 0.13), (-2.1, 1.16)),
        S(265, "M", (-59, -16), (5.0, 0.1), (818, 564), 26.0, (-0.094, 0.112), (1.34, -2.25)),
        S(273, "F", (-14, 22), (1.7, 6.3), (1021, 1124), 28.0, (0.095, -0.028), (-0.9, 1.3)),
        S(281, "C", (23, -11), (3.3, 0.83), (436, 517), 24.5, (-0.127, 0.083), (2.3, -0.24)),
        S(287, "F", (2, -6), (3.0, -1.6), (1160, 1016), 27.0, 0.015, (-0.87, 0.66)),
        # Instrumental. Turn past the tail in one unbroken crane move.
        S(
            293,
            "R",
            (26, 102),
            (2.0, 21.0),
            (1058, 1218),
            (32.0, 39.0),
            (0.018, -0.108),
            (-2.2, 2.66),
            0.45,
        ),
        S(305, "M", (-169, -214), (4.0, 0.46), (597, 862), 26.0, (-0.158, 0.104), (-2.9, 0.949)),
        S(313, "F", (93, 12), (16.0, 6.0), (1161, 1017), (36.0, 29.0), (-0.085, 0.034), (-2.32, 0.63)),
        S(321, "H", (-40, 16), (6.0, 1.0), (512, 357), 22.5, (0.122, -0.075), (1.52, -1.73)),
        S(327, "F", (-22, 11), (4.0, 1.0), (1272, 1004), 31.0, (-0.112, 0.087), (-1.53, 1.41)),
        # Hand, head, floor response and the break.
        S(337, "M", (8, 49), (1.0, 10.0), (673, 839), 28.0, (-0.155, 0.124), (1.0, -2.1)),
        S(345, "F", (-56, -21), (22.0, 4.0), (1039, 978), 31.0, (0.08, -0.059), (-3.1, 1.1)),
        S(351, "H", (48, 26), (2.0, 7.0), (541, 432), 26.0, (0.047, -0.118), (1.1, -1.3)),
        S(357, "F", (19, 1), (2.5, 0.5), (1125, 1019), 27.0, (-0.116, 0.046), (-0.72, 0.87)),
        S(365, "C", (23, 9), (4.0, -0.35), (357, 392), 21.0, (0.145, -0.065), (-1.86, 0.84)),
        S(369, "F", (-25, 19), (31.0, 4.0), (1364, 1047), (39.0, 29.0), (-0.129, 0.064), (2.84, -0.88)),
        S(377, "M", (15, -8), (4.0, 1.0), (742, 523), 25.0, (0.113, -0.064), (-1.15, 0.69)),
        # Return of the sun and last refrain.
        S(385, "F", (-3, 9), (0.3, 4.0), (1092, 1001), 27.0, 0.0, (-0.72, 0.64)),
        S(393, "F", (31, -14), (12.0, 2.4), (1053, 1109), 31.0, (0.077, -0.093), (1.56, -1.13)),
        S(399, "C", (-49, -14), (2.0, 6.0), (453, 325), 22.0, (-0.115, 0.123), (-1.71, 1.02)),
        S(406, "M", (-11, 39), (4.5, 0.23), (767, 897), 27.0, (0.117, -0.068), (1.63, -0.893)),
        S(413, "F", (27, -13), (1.2, 13.0), (1098, 1068), 31.0, (-0.063, 0.038), (-1.6, 1.34)),
        S(421, "W", (-4, 29), (3.0, 24.0), (1014, 1321), (30.0, 39.0), (0.03, -0.074), (-1.36, 1.7)),
        S(429, "F", (2, -41), (16.0, 1.0), (1114, 1048), 30.0, (-0.083, 0.108), (2.21, -1.2)),
        S(434, "C", (-94, -41), (5.0, 4.4), (426, 531), 23.0, (-0.147, 0.053), (1.52, -0.98)),
        S(440, "F", (-8, 9), (0.0, 4.6), (1021, 1105), 29.0, 0.014, (0.879, -1.38)),
        S(449, "R", (18, -27), (21.0, 4.0), (1280, 1004), 35.0, (0.048, -0.053), (-2.8, 1.14)),
        S(457, "M", (-6, 24), (1.0, 5.0), (769, 531), 27.0, (0.0, 0.115), (-1.0, 1.0)),
        S(463, "W", (22, 7), (3.0, 7.0), (1012, 1303), (31.0, 37.0), (0.21, 0.386), (0.79, 0.0), 0.85),
    ]


def tween(pair, u):
    if np.ndim(pair) == 0:
        return np.full(len(u), float(pair))
    l, r = pair
    return (1.0 - u) * l + u * r


def build_track(rig):
    cutsheet = cuts()
    out = np.zeros((LAST, 11))
    hip = rig.pin("Hips")
    head = rig.move("Head", [0.0, 734.0, 32.0])
    eyes = rig.move("Head", [0.0, 719.0, 45.0])
    end = rig.tip("HandL")
    other = rig.tip("HandR")
    chest = rig.pin("Chest")
    foot = (rig.pin("FootL") + rig.pin("FootR")) * 0.5
    path = gs(hip, 0.197 * FPS)
    eyes = gs(eyes, 0.062 * FPS)
    head = gs(head, 0.082 * FPS)
    hands = gs((end + other) * 0.5, 0.125 * FPS)
    full = path.copy()
    full[:, 1] = 412.0 + (path[:, 1] - 439.0) * 0.397
    full[:, 1] += smooth(gs(np.maximum(end[:, 1], other[:, 1]), 0.112 * FPS), 780.0, 889.0) * 22.0
    upper = head * 0.526 + gs(chest, 0.114 * FPS) * 0.474
    footpos = gs(foot, 0.139 * FPS)
    footpos[:, 1] = 123.0 + gs(foot[:, 1], 0.186 * FPS) * 0.429
    first = [at(s.beat) for s in cutsheet] + [LAST]
    for j, shot in enumerate(cutsheet):
        low = first[j]
        high = first[j + 1]
        a = np.arange(low, high)
        i = np.clip(a - round(DELAY * FPS), 0, rig.F - 1)
        u = (a - low) / (high - low)
        u = u * (1.0 - shot.ease) + smooth(u) * shot.ease
        kind = shot.frame
        span = tween(shot.span, u)
        if kind in ("F", "W", "R"):
            target = full[i].copy()
        elif kind == "D":
            target = footpos[i].copy()
        elif kind == "C":
            target = eyes[i] * 0.76 + head[i] * 0.24
            target += 0.067 * (hands[i] - target)
            target[:, 1] -= span * 0.089
        elif kind == "H":
            target = upper[i] * 0.884 + hands[i] * 0.116
            target[:, 1] -= span * 0.01
        elif kind == "M":
            target = 0.36 * head[i] + 0.64 * path[i]
            target[:, 1] += 19.0
        # No positional jumps between the joints of an arm gesture.
        target[:, 1] += shot.pitch
        out[a] = np.column_stack(
            [
                target,
                span,
                tween(shot.az, u),
                tween(shot.elev, u),
                tween(shot.roll, u),
                tween(shot.fov, u),
                tween(shot.slide, u),
                u * 0,
                np.full(len(i), j),
            ]
        )
    return out, first


def lens(row, size=(1920, 1080)):
    return Camera(size, row[:3], *row[3:10])


from meshdata import skin_vertices
from numba import njit, prange


@njit(cache=True, fastmath=True, parallel=True)
def project_bounds(mats, times, poses, p, n, j, w, flags):
    out = np.zeros((len(mats), 5, 4))
    for f in prange(len(mats)):
        xyz = np.empty((len(p), 6), np.float32)
        skin_vertices(p, n, j, w, poses[times[f]], xyz)
        out[f, :, 0] = 1.0e8
        out[f, :, 1] = 1.0e8
        out[f, :, 2] = -1.0e8
        out[f, :, 3] = -1.0e8
        m = mats[f]
        for v in range(len(p)):
            a, b, c = xyz[v, 0], xyz[v, 1], xyz[v, 2]
            z = m[3, 0] * a + m[3, 1] * b + m[3, 2] * c + m[3, 3]
            if z < 15.0:
                continue
            x = (m[0, 0] * a + m[0, 1] * b + m[0, 2] * c + m[0, 3]) / z
            y = (m[1, 0] * a + m[1, 1] * b + m[1, 2] * c + m[1, 3]) / z
            side = flags[v]
            out[f, side, 0] = min(x, out[f, side, 0])
            out[f, side, 1] = min(y, out[f, side, 1])
            out[f, side, 2] = max(x, out[f, side, 2])
            out[f, side, 3] = max(y, out[f, side, 3])
        out[f, 0, 0] = np.min(out[f, :, 0])
        out[f, 0, 1] = np.min(out[f, :, 1])
        out[f, 0, 2] = np.max(out[f, :, 2])
        out[f, 0, 3] = np.max(out[f, :, 3])
    return out


def measure(rig, track, size=(1920, 1080)):
    m = MeshData()
    flags = np.zeros(len(m.co), "i")
    for k, sl in m.meshes.items():
        if k.startswith(("Horn", "Crest", "Portrait", "Face.Motion", "Cap", "Forelock")):
            flags[sl] = 1
        if k.startswith(("Steps_11", "Anklet")):
            flags[sl] = 2
        if k.startswith(("Hands", "Bracelet")):
            flags[sl] = 3
        if k.startswith("Wing"):
            flags[sl] = 4
    times = np.clip(np.arange(len(track)) - round(DELAY * FPS), 0, rig.F - 1)
    cams = [lens(row, size) for row in track]
    mats = np.stack([c.perspective @ c.view for c in cams])
    return project_bounds(mats, times, rig.T, m.co, m.norm, m.joints, m.weights, flags)


def safe_gate(rig, folder):
    t, starts = build_track(rig)
    bound = measure(rig, t)
    print("Projected full cast", flush=True)
    shots = cuts()
    diag = []
    new = bound.copy()
    for j, s in enumerate(shots):
        a, b = starts[j : j + 2]
        cur = t[a:b]
        group = s.frame
        mask = {"C": 1, "M": 1, "H": 1, "D": 2}.get(group, 0)
        box = bound[a:b, mask].copy()
        whole = mask == 0
        fullSpan = cur[:, 3].copy()
        # In a portrait keep the tips of the horns within view; the lower
        # ends of the locks and the swinging earrings can cross the gate.
        if mask == 1:
            foot = box[:, 1]
            bottom = np.maximum(foot, box[:, 3] - 1.31)
            y0, y1 = bottom, box[:, 3]
            if group in ("M", "H", "C"):
                # Favour the hands when they enter above the dancer's horns.
                y1 = np.maximum(y1, np.minimum(y1 + 0.588, bound[a:b, 3, 3]))
        elif mask == 2:
            y0, y1 = box[:, 1], np.minimum(box[:, 3], box[:, 1] + 1.71)
        else:
            y0, y1 = box[:, 1], box[:, 3]
        lim = 0.886 if group != "D" else 0.867
        xlo, xhi = box[:, 0], box[:, 2]
        base = cur[:, 8]
        lat = np.maximum((xhi - base) / (0.941 - base), (base - xlo) / (0.941 + base))
        vertical = (y1 - y0) / (2.0 * lim)
        expand = np.maximum(1.0, np.maximum(lat, vertical))

        # Track a smooth envelope, rather than zooming to every flutter.
        def stabilise(y, rad=37, blur=17.7):
            return gs(maximum_filter1d(y, rad * 2 + 1, mode="nearest"), blur)

        ex = np.maximum(stabilise(expand, 33), expand - 0.023)
        if whole:
            ex += 0.015
        drop = stabilise(np.maximum(y1 / ex - lim, 0), 23, 12.6)
        raise_ = stabilise(np.maximum(-lim - y0 / ex, 0), 23, 12.6)
        lift = raise_ - drop
        extra = np.maximum((y1 / ex + lift) / 0.912, -(y0 / ex + lift) / 0.912)
        ex *= np.maximum(1.0, stabilise(extra, 27, 13.2))
        lift = gs(np.clip(lift, -0.367, 0.367), 7.0)
        cur[:, 9] = lift
        cur[:, 3] *= ex
        cur[:, 7] = np.arctan(np.tan(cur[:, 7] * rad * 0.5) * ex) * 2.0 / rad
        for side in [0, 2]:
            new[a:b, :, side] = (bound[a:b, :, side] - base[:, None]) / ex[:, None] + base[:, None]
        for side in [1, 3]:
            new[a:b, :, side] = bound[a:b, :, side] / ex[:, None] + lift[:, None]
        safe = new[a:b, mask]
        diag.append(
            [
                j,
                group,
                round(s.beat, 2),
                int(a),
                int(b),
                *np.round(
                    [
                        np.max(ex),
                        np.min(lift),
                        np.max(lift),
                        np.min(safe[:, 0]),
                        np.max(safe[:, 2]),
                        np.min(safe[:, 1]),
                        np.max(safe[:, 3]),
                    ],
                    3,
                ),
            ]
        )
    root = Path(folder)
    np.savez(root / "camera.npz", path=t, first=starts, mode=[s.frame for s in shots], limits=new)
    (root / "shots.tsv").write_text(
        "shot\tframe\tbeat\tin\tout\tscale\tlift1\tlift2\tleft\tright\tbottom\ttop\n"
        + "\n".join("\t".join(map(str, row)) for row in diag)
    )
    print("Saved camera file", len(t), "frames;", len(shots), "shots")


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1])
    safe_gate(Take(root / "dance60.npz"), root)
