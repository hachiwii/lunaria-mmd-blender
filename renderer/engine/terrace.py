"""The Moon Gate, fluted sanctuary columns and the mirrored dais."""

from gild import *
from flora import grove

CENTER = np.array([0.0, 0.0, 290.0])
RAD = 1936.0


def _bow(a, b, c, segments):
    """Quadratic path with endpoints on the supporting metalwork."""
    t = np.linspace(0, 1, segments + 1)[:, None]
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t**2 * c


def _leaf(b, a, bend, tip, width, depth, color, normal=(0, 0, 1), segments=8):
    """A gently domed metal leaf, elliptical in section, tapering at both ends."""
    p = _bow(a, bend, tip, segments)
    axis = unit(np.gradient(p, axis=0))
    side = unit(np.cross(axis, normal))
    front = np.cross(side, axis)
    phi = np.linspace(0, tau, 9)
    t = np.linspace(0, 1, segments + 1)
    size = np.maximum(0.026, np.sin(pi * t) ** 0.88 * (1.3 - 0.6 * t))
    offsets = (
        width * np.sin(phi)[None, :, None] * side[:, None]
        + depth * np.cos(phi)[None, :, None] * front[:, None]
    )
    b.grid(p[:, None] + offsets * size[:, None, None], color, ao=(0.76 + t[:, None] * 0.24), wrap=True)


def _pendant(b, x, y, r, color=M.Crystal):
    """A cabochon hung in an open lozenge, always viewed in the gate plane."""
    for s in (-1, 1):
        arc = _bow([x, y - 1.64 * r, 0], [x + s * 1.91 * r, y, 0], [x, y + 1.64 * r, 0], 9)
        b.tube(arc, 0.14 * r, M.Gold, 6, ref=[0, 0, 1])
    b.orb([x, y, 0], np.array([0.64, 1.12, 0.59]) * r, color, 10, 6)


def lamp():
    b = Stone()
    # Fluted cap and bracket. Gold edges stand proud of the coloured shade.
    b.lathe(
        O,
        [(-0.946, 0.012), (-0.816, 0.081), (-0.762, 0.085), (-0.706, 0.056),
         (-0.638, 0.144), (-0.557, 0.245), (-0.490, 0.314), (-0.452, 0.300),
         (-0.417, 0.214)],
        M.Gold, 20,
    )
    b.ring([0, -0.651, 0], 0.141, 0.031, M.Gold, sides=20)
    b.lathe(
        O,
        [(-0.457, 0.221, 0.8), (-0.397, 0.264), (-0.271, 0.309), (-0.079, 0.340),
         (0.106, 0.338), (0.251, 0.299), (0.361, 0.215, 0.8)],
        M.Light, 24,
    )
    arch = [(-0.47, 0.250), (-0.348, 0.306), (-0.166, 0.355),
            (0.052, 0.362), (0.202, 0.336), (0.341, 0.261)]
    for j in range(8):
        a = j * tau / 8
        b.tube(
            [radial(a, r, y) for y, r in arch],
            [0.043, 0.029, 0.021, 0.020, 0.026, 0.041], M.Gold, 6,
        )
    b.lathe(
        O,
        [(0.264, 0.23, 0.64), (0.295, 0.371, 0.76), (0.332, 0.439),
         (0.367, 0.458), (0.397, 0.427), (0.402, 0.329)],
        M.Gold, 24,
    )
    b.lathe(
        O,
        [(0.386, 0.406), (0.431, 0.318), (0.508, 0.223),
         (0.581, 0.165), (0.688, 0.104)],
        M.Enamel, 24, cols=8,
    )
    b.lathe(O, [(0.574, 0.135), (0.631, 0.172), (0.674, 0.143),
                (0.733, 0.071), (0.846, 0.031)], M.Gold, 16)
    b.ring(O, 0.537, 0.023, M.Gold, xmat(0.59), 44, 6)
    b.ring(O, 0.644, 0.014, M.ArcLight, xmat(1.42), 48, 5)
    return b.array()


def _coronet(b):
    # Paired ivory and chased-gold leaves support the luminous finial. Leave
    # air between the tips so that it silhouettes against both day and dusk.
    blade = Stone()
    _leaf(blade, [0, 0.818, 0.044], [0, 0.899, 0.129], [0, 1.017, 0.099],
          0.032, 0.013, M.Gold)
    _leaf(blade, [0, 0.850, 0.081], [0, 0.91, 0.133], [0, 0.990, 0.106],
          0.021, 0.009, M.Pearl, segments=6)
    v = blade.array()
    for j in range(6):
        b.place(v, rot=ymat(j * tau / 6))
    b.lathe(O, [(0.817, 0.064), (0.859, 0.081), (0.899, 0.067),
                (0.937, 0.047)], M.Gold, 24)
    b.lathe(
        O,
        [(0.857, 0.012), (0.895, 0.057), (0.961, 0.067),
         (1.020, 0.049), (1.060, 0.027), (1.106, 0.001)],
        M.Gold, 12, smooth=False,
    )
    b.ring([0, 0.934, 0], 0.112, 0.007, M.ArcLight, xmat(0.141), 48, 6)
    b.ring([0, 0.955, 0], 0.122, 0.0045, M.Gold, xmat(-0.133), 48, 6)


def pillar():
    b = Stone()
    b.lathe(
        O,
        [(-0.219, 0.005, 0.7), (-0.120, 0.078), (-0.073, 0.108),
         (-0.024, 0.130), (0.049, 0.112), (0.095, 0.091), (0.148, 0.079),
         (0.230, 0.072), (0.465, 0.069), (0.638, 0.064), (0.709, 0.071),
         (0.774, 0.109), (0.808, 0.12), (0.852, 0.104), (0.857, 0.015)],
        M.Marble, 40,
    )
    for y, r, th, c in [
        (-0.054, 0.136, 0.018, M.Gold), (-0.022, 0.146, 0.024, M.Pearl),
        (0.018, 0.132, 0.021, M.Enamel), (0.055, 0.115, 0.022, M.Gold),
        (0.090, 0.101, 0.012, M.Gold), (0.705, 0.084, 0.011, M.Pearl),
        (0.727, 0.094, 0.014, M.Gold), (0.780, 0.112, 0.025, M.Pearl),
        (0.824, 0.124, 0.024, M.Gold),
    ]:
        cornice(b, y, r, c, 32, th)
    # Raised flutes, with small, shadowed enamel recesses at either end.
    flute = Stone()
    flute.tube(
        [[0, y, r] for y, r in [(0.091, 0.095), (0.160, 0.080), (0.234, 0.072),
                               (0.474, 0.069), (0.641, 0.063), (0.704, 0.076), (0.775, 0.102)]],
        [0.015, 0.010, 0.009, 0.008, 0.008, 0.010, 0.019], M.Gold, 7,
    )
    _leaf(flute, [0, 0.067, 0.092], [0, 0.176, 0.081], [0, 0.306, 0.072],
          0.022, 0.012, M.Crystal)
    _leaf(flute, [0, 0.544, 0.069], [0, 0.690, 0.071], [0, 0.774, 0.111],
          0.018, 0.009, M.Gold)
    tooth = Stone()
    _leaf(tooth, [0, 0.726, 0.080], [0, 0.774, 0.128], [0, 0.857, 0.129],
          0.031, 0.015, M.Pearl, segments=7)
    tooth.orb([0, 0.8, 0.126], [0.013, 0.023, 0.010], M.Crystal, 8, 4)
    blades, stones = flute.array(), tooth.array()
    for j in range(8):
        b.place(blades, rot=ymat(j * tau / 8))
        b.place(stones, rot=ymat((j + 0.5) * tau / 8))
    _coronet(b)
    return b.array()


def _height(t):
    return 0.74 + 0.354 * np.cos(t) + 0.154 * (1.0 - np.abs(np.sin(t))) ** 3


def _moon(b):
    # The four compass points sit in a pierced gold quatrefoil.
    at = np.array([0, 1.267, 0])
    b.ring(at, 0.105, 0.009, M.Gold, xmat(pi / 2), 64, 8)
    b.ring(at, 0.089, 0.005, M.ArcLight, xmat(pi / 2), 54, 6)
    petal = Stone()
    for side in (-1, 1):
        petal.tube(
            _bow([0, 0, 0], [side * 0.048, 0.048, 0], [0, 0.104, 0], 10),
            0.0055, M.Gold, 6, ref=[0, 0, 1],
        )
    petal.place(crystal_shard(6), [0, 0.108, 0], [0.043, 0.036, 0.043],
                paint={M.Crystal: M.Gold})
    data = petal.array()
    for j in range(4):
        b.place(data, at, rot=zmat(j * pi / 2))
    for s in (-1, 1):
        # A pair of broad vanes fans out from the keystone.
        start = [s * 0.069, 1.219, 0]
        end = [s * 0.239, 1.320, 0]
        _leaf(b, start, [s * 0.193, 1.242, 0], end, 0.022, 0.012, M.Pearl, segments=12)
        b.tube(_bow(start, [s * 0.190, 1.210, 0], end, 14),
               np.linspace(0.006, 0.0014, 15), M.Gold, 6, ref=[0, 0, 1])
        b.tube(_bow([s * 0.095, 1.265, 0], [s * 0.172, 1.292, 0],
                    [s * 0.187, 1.353, 0], 10),
               np.linspace(0.012, 0.0013, 11), M.Gold, 7, ref=[0, 0, 1])
    # Set the gem on both faces of the keystone rather than inside the arch.
    for side in (-1, 1):
        b.orb(at + [0, 0, 0.023 * side], [0.039, 0.059, 0.022], M.Gold, 14, 8)
        b.orb(at + [0, 0, 0.035 * side], [0.031, 0.049, 0.025], M.Crystal, 14, 8)


def _tracery(b, s):
    # Each roundel is tangent to the outer archivolt. The smaller upper bays
    # follow the sloping crest, avoiding isolated rings above the stone.
    for i, (a, r) in enumerate([(0.272, 0.031), (0.485, 0.040), (0.724, 0.043), (0.966, 0.032)]):
        h = _height(a)
        slope = (-0.354 * sin(a) - 0.462 * (1 - sin(a)) ** 2 * cos(a)) / (0.42 * cos(a))
        axis = unit(np.array([-s * slope, 1.0, 0]))
        at = np.array([0.42 * s * sin(a), h + 0.025, 0]) + axis * (r + 0.007)
        b.ring(at, r, 0.0056, M.Gold, xmat(pi / 2), 28, 6)
        if i in (1, 2):
            b.place(crystal_shard(6), at, [r, r * 1.025, r * 0.74], zmat(s * pi / 4))
    ref = np.array([0.42 * s, 0.82, 0])
    for x, y, material in ((0.128, 0.318, M.Gold), (0.217, 0.220, M.Pearl)):
        root = ref + [s * 0.037, 0.0, 0]
        tip = ref + [s * x, y, 0]
        path = _bow(root, ref + [s * x * 0.886, 0.044, 0], tip, 16)
        b.tube(path, np.linspace(0.020, 0.0012, 17), material, 8, ref=[0, 0, 1])
    bridge = _bow(ref + [s * 0.099, 0.123, 0], ref + [s * 0.151, 0.106, 0],
                  ref + [s * 0.172, 0.087, 0], 8)
    b.tube(bridge, 0.006, M.Gold, 6, ref=[0, 0, 1])


def _banner(b, s):
    # Hem, body and swallowtail share a single continuous grid so they all
    # inherit the same displacement in the banner shader.
    x = 0.565 * s
    b.tube([[0.469 * s, 0.697, 0], [0.643 * s, 0.697, 0]], 0.009, M.Gold, 8)
    b.orb([0.646 * s, 0.697, 0], 0.016, M.Gold, 10, 6)
    b.tube(_bow([0.476 * s, 0.628, 0], [0.516 * s, 0.643, 0], [0.533 * s, 0.697, 0], 8),
           0.006, M.Gold, 6, ref=[0, 0, 1])
    v = np.linspace(0.0, 1.0, 29)[:, None]
    u = np.linspace(-0.060, 0.060, 15)[None, :]
    xx = x + u + v * 0.021
    yy = 0.691 - v * (0.363 + 0.086 * np.abs(u * 14.0))
    zz = (1 - np.exp(-9 * v)) * (0.022 * np.sin(v * 8 + u * 8) + 0.006 * np.cos(u * 91 + v * 3))
    b.grid(np.stack([xx, yy, zz], 2), M.Banner, ao=0.93 + zz * 3.4)


def gate():
    b = Stone()
    col = pillar()
    lamps = lamp()
    # Two stepped archivolts with a darker blue reveal between them.
    a = np.linspace(-pi / 2, pi / 2, 97)
    q = np.stack((0.42 * np.sin(a), _height(a), a * 0), 1)
    t = q.copy()
    t[:, 0] *= 0.952
    t[:, 1] -= 0.047
    zref = [0, 0, 1]
    b.tube(q, 0.024, M.Marble, n=14, ref=zref)
    b.tube(q + [0, 0.025, 0], 0.011, M.Gold, n=9, ref=zref)
    b.tube(t, 0.014, M.Enamel, n=10, ref=zref)
    b.tube(t + [0, -0.019, 0], 0.0055, M.ArcLight, n=6, ref=zref)
    for s in (-1, 1):
        b.tube(q + [0, -0.014, s * 0.014], 0.009, M.Gold, n=7, ref=zref)
        b.place(col, [0.42 * s, 0, 0])
        _tracery(b, s)
        _banner(b, s)
    _moon(b)
    for x, y, size in [(0, 0.77, 0.094), (-0.258, 0.684, 0.059), (0.258, 0.684, 0.059)]:
        top = _height(np.arcsin(x / (0.42 * 0.952))) - 0.047
        b.tube([[x, y + size * 0.779, 0], [x, top, 0]], size * 0.042, M.Gold, n=6)
        _pendant(b, x, top - 0.061, size * 0.314)
        b.place(lamps, [x, y, 0], size)
    return b


def footlamp():
    """A lotus bowl, with low gold leaves framing a brighter lamp."""
    b = Stone()
    b.lathe(
        O,
        [(-0.08, 0.390), (0.032, 0.406), (0.094, 0.341),
         (0.203, 0.246), (0.320, 0.212), (0.369, 0.236),
         (0.436, 0.32), (0.504, 0.313), (0.56, 0.105)],
        M.Pearl, 32,
    )
    cornice(b, 0.038, 0.43, M.Gold, 32, 0.046)
    cornice(b, 0.506, 0.351, M.Gold, 32, 0.059)
    b.lathe(O, [(0.144, 0.313, 0.75), (0.232, 0.253), (0.337, 0.232),
                (0.417, 0.307)], M.Enamel, 28)
    b.ring([0, 0.161, 0], 0.312, 0.021, M.Gold, sides=44)
    b.place(lamp(), [0, 0.705, 0], 0.426)
    blade = Stone()
    _leaf(blade, [0, 0.461, 0.201], [0, 0.618, 0.307], [0, 1.01, 0.358],
          0.097, 0.036, M.Gold, segments=9)
    _leaf(blade, [0, 0.569, 0.283], [0, 0.700, 0.349], [0, 0.956, 0.36],
          0.064, 0.020, M.Pearl, segments=7)
    blade.orb([0, 1.018, 0.358], 0.033, M.Gold, 8, 5)
    fins = blade.array()
    for k in range(6):
        b.place(fins, rot=ymat(tau * k / 6))
    return b


def _dais():
    b = Stone()
    # Bevel the three concentric steps. Keep the top of all masonry below
    # the mirrored surface, so the inlay and reflections remain uninterrupted.
    b.lathe(
        O,
        [(-669, 1027), (-476, 1784), (-298, 2090), (-104, 2188),
         (-84, 2188), (-76, 2184), (-74, 2177), (-74, 2102),
         (-71, 2096), (-43, 2096), (-37, 2092), (-35, 2086),
         (-35, 2002), (-31, 1996), (-14, 1996), (-8, 1993),
         (-6, 1985), (-6, 1920)],
        M.Marble, 432,
    )
    b.lathe(O, [(-375, 1831, 0.78), (-312, 2131), (-276, 2154), (-261, 2088)], M.Gold, 288)
    b.lathe(O, [(-247, 2156), (-181, 2179), (-136, 2189)], M.Enamel, 288, cols=96.0)
    b.ring([0, -123, 0], 2177, 16, M.ArcLight, None, 288, 8)
    for h, r, th in [(-83, 2189, 6.0), (-38, 2096, 5.7), (-11, 1996, 5.7), (-4, 1938, 4.8)]:
        b.ring([0, h, 0], r, th, M.Gold, None, 432, 8)
    # A blue ribbon extends the porcelain clock face into its rim.
    b.lathe(O, [(-6, 1983), (-4, 1979), (-4, 1947), (-6, 1943)], M.Enamel, 432)
    bezel = Stone()
    # Gilded hour points with inset stones and paired gold leaves.
    edge = _bow([0, -3, 1964], [76, -3, 1991], [144, -3, 1959], 10)
    for s in (-1, 1):
        bezel.tube(edge * [s, 1, 1], 2.6, M.Gold, 6, ref=[0, 1, 0])
    bezel.orb([0, -3, 1963], [34, 7, 18], M.Gold, 16, 6)
    bezel.orb([0, 0, 1963], [23, 7, 13], M.Crystal, 14, 5)
    bezel.orb([0, -176, 2185], [80, 53, 30], M.Gold, 16, 6)
    bezel.orb([0, -176, 2202], [55, 39, 21], M.Crystal, 12, 5)
    hours = bezel.array()
    for k in range(36):
        b.place(hours, rot=ymat(tau * k / 36))
    return b


def _walk(i):
    """One section of the garden gallery, with a suspended scalloped truss."""
    link = Stone()
    a0 = i * tau / 7
    step = tau / 7
    # Curved deck with a dark soffit, seen from above between the flowering islands.
    link.lathe(
        O,
        [(-844, 5670, 0.62), (-804, 5932, 0.76), (-735, 5932), (-716, 5902),
         (-716, 5296), (-743, 5260), (-804, 5260, 0.88), (-844, 5670, 0.62)],
        M.Pearl, 56, start=a0, turn=step,
    )
    for y, r, th, m in [
        (-754, 5931, 28, M.Gold), (-779, 5260, 36, M.Gold),
        (-679, 5312, 29, M.Enamel), (-1056, 5770, 13, M.ArcLight),
    ]:
        link.ring([0, y, 0], r, th, m, None, 56, 8, (a0, a0 + step))
    for j in range(6):
        t = np.linspace(0, pi, 19)
        a = a0 + step * (j + t / pi) / 6
        r = 5328 + 165 * np.sin(t)
        y = -1048 + 221 * np.sin(t)
        arc = np.stack((r * np.sin(a), y, r * np.cos(a)), 1)
        link.tube(arc, 34, M.Pearl, n=7, ref=radial(a0 + step * (j + 0.5) / 6))
        pedestal = radial(a[0], 5328)
        link.lathe(pedestal, [(-1136, 6), (-1033, 76), (-827, 85), (-762, 112),
                            (-698, 52), (-589, 4)], M.Gold, 12)
        link.tube([arc[0], radial(a[0], 5770, -1056)], 19, M.Gold, 6)
    return link


def install(city):
    city.add("Dais", _dais(), CENTER, layer=1)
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
        city.add(f"GardenWalk{i:02d}", _walk(i), CENTER, layer=3)
