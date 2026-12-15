"""Votive lamps, suspended crystal petals, fluted temple gates and dais."""

from gild import *
from flora import grove

CENTER = np.array([0.0, 0.0, 290.0])
RAD = 1936.0


def lamp():
    b = Stone()
    b.lathe(
        O,
        [(-1.0, 0.013), (-0.87, 0.121), (-0.73, 0.135), (-0.68, 0.195), (-0.52, 0.208), (-0.39, 0.30)],
        M.Gold,
        8,
    )
    b.lathe(
        O,
        [(-0.47, 0.202, 0.79), (-0.30, 0.268, 1.0), (0.214, 0.305, 1.0), (0.429, 0.218, 0.79)],
        M.Light,
        8,
    )
    for j in range(8):
        a = j * tau / 8
        b.tube(
            [
                radial(a, r, y)
                for r, y in [(0.269, -0.441), (0.305, -0.28), (0.347, 0.215), (0.224, 0.461)]
            ],
            [0.033, 0.024, 0.019, 0.036],
            M.Gold,
            5,
        )
    b.lathe(
        O,
        [
            (0.301, 0.23),
            (0.346, 0.421),
            (0.387, 0.443),
            (0.57, 0.19),
            (0.67, 0.115),
            (0.734, 0.052),
            (0.84, 0.038),
        ],
        M.Gold,
        8,
    )
    b.lathe(O, [(0.389, 0.419), (0.503, 0.246), (0.59, 0.188)], M.Enamel, 8)
    b.ring(O, 0.542, 0.024, M.Gold, xmat(0.59), 24, 4)
    b.ring(O, 0.644, 0.014, M.ArcLight, xmat(1.42), 32, 4)
    b.orb([0.0, -0.146, 0.0], [0.342, 0.546, 0.341], M.Light, 8, 5)
    return b.array()


def pillar():
    b = Stone()
    for y, r, c in [
        (-0.05, 0.134, M.Gold),
        (-0.02, 0.146, M.Pearl),
        (0.01, 0.133, M.Enamel),
        (0.06, 0.114, M.Gold),
        (0.092, 0.101, M.Gold),
        (0.72, 0.087, M.Gold),
        (0.78, 0.106, M.Pearl),
        (0.827, 0.121, M.Gold),
    ]:
        cornice(b, y, r, c, 16, 0.026)
    b.lathe(
        O,
        [
            (-0.21, 0.016, 0.7),
            (-0.103, 0.089),
            (-0.048, 0.123),
            (0.036, 0.124),
            (0.076, 0.091),
            (0.197, 0.070),
            (0.69, 0.065),
            (0.755, 0.098),
            (0.814, 0.12),
            (0.852, 0.104),
            (0.86, 0.001),
        ],
        M.Marble,
        16,
    )
    for i in range(8):
        a = i * tau / 8
        b.tube(
            [
                radial(a, r, y)
                for r, y in [(0.082, 0.101), (0.071, 0.17), (0.064, 0.646), (0.084, 0.738)]
            ],
            [0.016, 0.012, 0.009, 0.012],
            M.Gold,
            5,
        )
        b.place(crystal_shard(), radial(a, 0.089, 0.164), [0.038, 0.102, 0.039], ymat(a))
    b.place(crystal_shard(), [0, 0.905, 0], 0.198, ymat(0.28), paint={M.Crystal: M.Gold})
    b.ring([0, 0.934, 0], 0.102, 0.007, M.ArcLight, xmat(0.141), 34, 4)
    return b.array()


def gate():
    # The central opening is cut free of the vault. Both archivolts continue
    # down into the fluted capitals, and a pendulum hangs at the cusp.
    b = Stone()
    col = pillar()
    for s in (-1.0, 1.0):
        b.place(col, [0.42 * s, 0.0, 0])
    # Double ascending lancet with slender gold inlays and tracery.
    v = np.linspace(-1, 1, 61)
    x = np.sin(v * pi * 0.5)
    y = 0.74 + 0.354 * np.cos(v * pi * 0.5) + 0.154 * (1.0 - abs(x)) ** 3
    q = np.stack((0.42 * x, y, x * 0), 1)
    t = q.copy()
    t[:, 0] *= 0.952
    t[:, 1] -= 0.047
    b.tube(q, 0.024, M.Marble, n=10, ref=[0, 0, 1])
    b.tube(q + [0, 0.025, 0.002], 0.011, M.Gold, n=7, ref=[0, 0, 1])
    b.tube(q + [0, -0.014, 0.014], 0.009, M.Gold, n=6, ref=[0, 0, 1])
    b.tube(q + [0, -0.014, -0.014], 0.009, M.Gold, n=6, ref=[0, 0, 1])
    b.tube(t, 0.013, M.Enamel, n=8, ref=[0, 0, 1])
    b.tube(t + [0, -0.019, 0.0], 0.005, M.ArcLight, n=5, ref=[0, 0, 1])
    for s in [1, -1]:
        for i in range(5):
            a = 0.5 * pi * (i + 0.367) / 5.96
            h = 0.74 + 0.354 * cos(a) + 0.154 * (1.0 - sin(a)) ** 3
            at = [0.42 * s * sin(a), h + 0.056, 0]
            b.ring(at, 0.026 + 0.005 * i, 0.0055, M.Gold, xmat(pi / 2), 19, 5)
            if i % 2 == 0:
                b.orb(at, 0.014, M.Crystal, 6, 4)
        ref = np.array([0.42 * s, 0.82, 0.0])
        b.tube(
            [
                ref + [0, 0, 0.0],
                ref + [s * 0.041, 0.05, 0],
                ref + [s * 0.102, 0.154, 0],
                ref + [s * 0.121, 0.296, 0],
            ],
            [0.022, 0.020, 0.011, 0.001],
            M.Gold,
            7,
            ref=[0.0, 0.0, 1.0],
        )
        b.tube(
            [
                ref + [s * 0.022, 0.0, 0.0],
                ref + [s * 0.084, 0.032, 0],
                ref + [s * 0.141, 0.076, 0],
                ref + [s * 0.206, 0.204, 0],
            ],
            [0.023, 0.016, 0.011, 0.001],
            M.Pearl,
            7,
            ref=[0.0, 0.0, 1.0],
        )
    b.ring([0, 1.267, 0], 0.105, 0.009, M.Gold, xmat(pi / 2), 40, 6)
    b.ring([0, 1.267, 0], 0.089, 0.005, M.ArcLight, xmat(pi / 2), 40, 6)
    b.place(crystal_shard(6), [0, 1.276, 0], [0.102, 0.18, 0.103])
    b.tube([[0, 0.817, 0], [0, 1.251, 0]], 0.0035, M.Gold)
    b.place(lamp(), [0, 0.77, 0], 0.094)
    for side in [-1, 1]:
        x = side * 0.258
        b.tube([[x, 0.727, 0], [x, 0.915, 0]], 0.0026, M.Gold, n=5)
        b.place(lamp(), [x, 0.684, 0], 0.059)
        b.tube([[side * 0.47, 0.693, 0], [side * 0.631, 0.693, 0]], 0.008, M.Gold)
        v = np.linspace(0.0, 1.0, 16)
        u = np.linspace(-0.06, 0.06, 7)
        xx = side * 0.565 + u[None, :] + v[:, None] * 0.021
        yy = 0.69 - v[:, None] * 0.363 - 0.086 * v[:, None] * np.abs(u[None, :] * 14.0)
        zz = 0.021 * np.sin(v[:, None] * 8.0 + u * 8.0)
        b.grid(np.stack([xx, yy, zz], 2), M.Banner)
    return b


def footlamp():
    b = Stone()
    b.lathe(
        O,
        [
            (-0.225, 0.224),
            (-0.03, 0.379),
            (0.032, 0.396),
            (0.126, 0.302),
            (0.376, 0.236),
            (0.436, 0.32),
            (0.504, 0.313),
            (0.56, 0.105),
        ],
        M.Pearl,
        12,
    )
    cornice(b, 0.038, 0.43, M.Gold, 12, 0.046)
    cornice(b, 0.506, 0.351, M.Gold, 12, 0.059)
    b.place(lamp(), [0, 0.705, 0], 0.426)
    for k in range(5):
        a = tau * k / 5.0
        b.place(
            crystal_shard(6),
            radial(a, 0.195, 0.743),
            [0.207, 0.407, 0.185],
            ymat(a) @ xmat(0.248),
            paint={M.Crystal: M.Gold},
        )
    return b


def install(city):
    b = Stone()
    b.lathe(
        O,
        [
            (-669, 1027),
            (-476, 1784),
            (-298, 2090),
            (-104, 2188),
            (-74, 2188),
            (-74, 2096),
            (-35, 2096),
            (-35, 1996),
            (-6, 1996),
            (-6, 1920),
        ],
        M.Marble,
        196,
    )
    b.lathe(O, [(-375, 1831, 0.78), (-312, 2131), (-276, 2154), (-261, 2088)], M.Gold, 196)
    b.lathe(O, [(-247, 2156), (-181, 2179), (-136, 2189)], M.Enamel, 196, cols=96.0)
    b.ring([0, -123, 0], 2177, 16, M.ArcLight, None, 172, 6)
    for h, r in [(-83.0, 2189), (-38, 2096.0), (-9.0, 1996.0), (-5, 1937.0)]:
        b.ring([0, h, 0], r, 5.7, M.Gold, None, 210, 6)
    city.add("Dais", b, CENTER, layer=1)
    feet = footlamp().array()
    for k in range(18):
        a = (k + 0.5) * tau / 18.0
        city.add(
            f"Candles{k:02d}",
            feet,
            CENTER + radial(a, 2043.0, -43.0),
            142.0 if k % 3 == 0 else 126.0,
            ymat(a),
            layer=2,
        )
    gates = gate().array()
    gardens = [grove(j + 3).array() for j in range(5)]
    for k, a in enumerate([36, 76, 109, 147, 205, 258, 294, 327]):
        u = pi - a * pi / 180
        pos = CENTER + radial(u, 5580.0 + 160 * sin(1.37 * k), -719.0)
        city.add(f"Vault{k:02d}", gates, pos, 1786 + 205 * cos(k + 0.52), ymat(u), layer=3)
        for s in (-1.0, 1.0):
            p = CENTER + radial(u + 0.205 * s, 5030 + 254 * cos(k), -246.0 - 63 * cos(k + 0.24))
            city.add(
                f"Blossoms{k:02d}_{int(s)}",
                gardens[(k + int(s)) % len(gardens)],
                p,
                1020 + 213 * sin(2.91 * k + s),
                ymat(u + s * 0.407),
                layer=3,
            )
    # Bridges between the garden spurs lie below the mirrored top surface.
    for i in range(7):
        link = Stone()
        for y, r, th, m in [
            (-762, 5692, 102, M.Pearl),
            (-835, 5692, 66, M.Gold),
            (-706, 5572, 28, M.Enamel),
            (-1061, 5820, 13, M.ArcLight),
        ]:
            link.ring([0, -875, 0], r, th, m, None, 40, 7, (i * tau / 7, (i + 1.003) * tau / 7))
        city.add(f"GardenWalk{i:02d}", link, CENTER, layer=3)
