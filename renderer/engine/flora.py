"""Curved wind-trained trunks and cascading inflorescences for the outer court."""

from gild import *


def blossom(seed):
    r = np.random.default_rng(seed)
    uni = r.uniform
    b = Stone()
    clusters = []
    falls = []
    trunk = np.array(
        [
            [0.0, 0.0, 0.0],
            [-0.05, 0.076, 0.0],
            [-0.017, 0.186, 0.01],
            [0.071, 0.253, 0.025],
            [0.09, 0.364, 0.04],
            [0.13, 0.411, 0.028],
            [0.24, 0.50, 0.06],
        ]
    )
    b.tube(trunk, [0.044, 0.038, 0.034, 0.023, 0.021, 0.017, 0.012], M.Slate, n=7)
    for k in range(7):
        a = k * 2.4
        reach = uni(0.13, 0.36)
        base = trunk[1 + (k % 5)]
        end = base + radial(a, reach, uni(0.079, 0.189))
        mid = base + radial(a + 0.27, reach * 0.56, uni(0.006, 0.086))
        b.tube(
            [base, base + 0.51 * (mid - base) + [0, 0.03, 0.0], mid, end],
            [0.019, 0.015, 0.009, 0.004],
            M.Slate,
            5,
        )
        for t in range(4):
            p = mid + (end - mid) * (0.27 + 0.17 * t)
            dest = end + radial(a + uni(-1.7, 1.7), uni(0.05, 0.18), uni(-0.021, 0.071))
            b.tube(
                [p, 0.52 * p + 0.48 * dest + [0, 0.025, 0.0], dest], [0.009, 0.006, 0.002], M.Slate, 4
            )
            rad = uni(0.062, 0.113)
            clusters.append((dest, rad))
            if r.random() < 0.41:
                falls.append((dest, uni(0.084, 0.217)))
    for t in range(12):
        dest = trunk[-1] + radial(2.4 * t, 0.052 * np.sqrt(t), uni(-0.063, 0.093))
        clusters.append((dest, uni(0.076, 0.151)))
        if t % 4 == 0:
            falls.append((dest, uni(0.07, 0.14)))
    # Deliberately broken silhouette. Core blossoms support small,
    # intersecting flower cards in world space pointing in all directions.
    xs = []
    radii = []
    brightness = []
    hues = []
    for dest, rad in clusters:
        n = 39
        pt = r.normal(size=(n, 3))
        pt = unit(pt) * np.sqrt(uni(0.2, 1.0, size=(n, 1)))
        p = dest + pt * rad * [1.0, 0.706, 1.0]
        xs.append(p)
        radii.append(uni(0.013, 0.039, n))
        brightness.append(0.971 + 0.116 * pt[:, 1] + uni(-0.095, 0.08, n))
        hues.append(uni(0.14, 1.0, n))
        b.orb(dest, rad * np.array([0.751, 0.436, 0.716]), M.Petal, 7, 5, ao=uni(0.888, 1.03))
    for dest, h in falls:
        n = round(h * 134.0)
        d = np.linspace(0.0, 1.0, n)
        p = (
            dest
            + [uni(-0.07, 0.07), 0.0, uni(-0.07, 0.07)]
            + r.normal(size=(n, 3)) * (0.014 - 0.006 * d[:, None])
        )
        p[:, 1] -= h * d
        xs.append(p)
        radii.append(uni(0.010, 0.028, n) * (1.0 - d * 0.62))
        brightness.append(0.766 + d * 0.133)
        hues.append(0.46 + 0.074 * d)
    p = np.vstack(xs)
    rad = np.hstack(radii)
    n = unit(r.normal(size=p.shape))
    x = unit(np.cross(n, [0.0, 1.0, 0.0]))
    y = np.cross(n, x)
    v = np.array([[-1, -1], [1, -1], [-1, 1], [1, 1]])
    petals = p[:, None] + rad[:, None, None] * (x[:, None] * v[:, 0, None] + y[:, None] * v[:, 1, None])
    tri = (np.arange(len(n))[:, None] * 4 + [0, 1, 2, 1, 3, 2]).reshape(-1, 3)
    # The third normal component is a dye strength on these tiny cards.
    n[:, 2] = np.hstack(hues)
    b.add(
        petals.reshape(-1, 3),
        tri,
        M.Veil,
        np.tile(0.5 + 0.5 * v, (len(n), 1)),
        np.repeat(np.hstack(brightness), 4),
        np.repeat(n, 4, axis=0),
    )
    return b


def grove(seed):
    b = Stone()
    b.lathe(
        O,
        [
            (-0.791, 0.01),
            (-0.40, 0.069),
            (-0.29, 0.18),
            (-0.12, 0.323),
            (-0.06, 0.398),
            (-0.006, 0.456),
            (0.03, 0.43),
            (0.044, 0.009),
        ],
        M.Marble,
        24,
    )
    b.lathe(
        O, [(-0.516, 0.069, 0.81), (-0.457, 0.107), (-0.428, 0.101), (-0.406, 0.097, 0.72)], M.Gold, 16
    )
    b.lathe(O, [(-0.359, 0.142, 0.68), (-0.191, 0.281), (-0.144, 0.328)], M.Enamel, 20, cols=10.0)
    cornice(b, -0.065, 0.421, M.Gold, 24, 0.026)
    b.ring([0, 0.027, 0], 0.423, 0.026, M.Gold, None, 39, 5)
    rng = np.random.default_rng(seed + 181)
    for i in range(22):
        p = radial(i * 2.4, rng.uniform(0.285, 0.396), 0.047)
        q = rng.uniform(0.039, 0.097)
        b.orb(p, [q * 1.63, q * 0.91, q], M.Pine if i % 3 else M.Olive, 6, 4)
        b.orb(p + [0.031, 0.026, 0.021], [q * 0.97, q * 0.69, q], M.Olive if i % 3 else M.Petal, 6, 4)
        if i % 2 == 1:
            j = i * 2.4
            end = radial(j, 0.493, -rng.uniform(0.109, 0.55))
            b.tube(
                [p, radial(j, 0.449, 0.039), radial(j, 0.476, -0.058), end],
                [0.052, 0.06, 0.038, 0.002],
                M.Pine,
                n=5,
            )
            for k in range(7):
                s = k / 7.0
                at = radial(j + 0.067 * cos(k * 3.0), 0.482, -0.017 + end[1] * s)
                b.orb(
                    at,
                    (0.041 - 0.019 * s) * np.array([1.0, 1.38, 1.0]),
                    M.Olive if i % 3 else M.Petal,
                    5,
                    3,
                )
    b.place(blossom(seed), [0, 0.046, 0], 1.106, ymat(-0.038 + seed * 0.278))
    return b
