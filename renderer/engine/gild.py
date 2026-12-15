"""Crown spires, observatories, gardens and bridges."""

from stone import *

O = (0.0, 0.0, 0.0)


def cornice(b, h, r, m=M.Pearl, n=24, th=0.086):
    b.lathe(
        O,
        [
            (h - th, r * 0.905, 0.74),
            (h - 0.38 * th, r, 0.89),
            (h + 0.32 * th, r, 1.036),
            (h + 0.84 * th, r * 0.962, 1.0),
            (h + 0.9 * th, r * 0.842, 0.76),
        ],
        m,
        n,
    )


def _roof_profile(knots, segments):
    """Round the shoulder of each cupola without overshooting its silhouette."""
    if segments == 1:
        return knots
    y, r, light = np.asarray(knots).T
    secant = np.diff(r) / np.diff(y)
    slope = np.zeros_like(r)
    slope[0], slope[-1] = secant[0], secant[-1]
    for j, (a, b) in enumerate(zip(secant, secant[1:])):
        if a * b > 0:
            slope[j + 1] = 2 * a * b / (a + b)
    points = []
    for j in range(len(y) - 1):
        h = y[j + 1] - y[j]
        for i in range(segments):
            u = i / segments
            s = u * u * (3 - 2 * u)
            radius = (
                (1 - s) * r[j] + s * r[j + 1]
                + h * u * (1 - u) * ((1 - u) * slope[j] - u * slope[j + 1])
            )
            points.append((y[j] + u * h, radius, (1 - u) * light[j] + u * light[j + 1]))
    return points + [knots[-1]]


def _loggia(b, radius, bottom, top, bays, detailed):
    # Pointed arches follow the curve of the drum, leaving each window reveal
    # open. One angular repeat is also one UV repeat on the recessed wall.
    step = tau / bays
    v = np.linspace(-1.0, 1.0, 15 if detailed else 9)
    yaw = 0.5 * step * (1 + np.sin(0.5 * pi * v))
    rise = min(0.34 * (top - bottom), 0.64 * radius * step)
    y = top - 0.066 - rise * (1 - np.cos(0.5 * pi * v) + 0.47 * np.abs(v))
    path = np.stack([(radius + 0.029) * np.sin(yaw), y, (radius + 0.029) * np.cos(yaw)], axis=1)
    arch = Stone()
    arch.tube(path, 0.036, M.Pearl, 6 if detailed else 4, ref=radial(step / 2))
    if detailed:
        ridge = path + 0.036 * np.stack([np.sin(yaw), np.zeros_like(yaw), np.cos(yaw)], axis=1)
        arch.tube(ridge, 0.016, M.DeepGold, 5, ref=radial(step / 2))
        arch.place(crystal_shard(5), path[len(v) // 2] + radial(step / 2, 0.061),
                   (0.093, 0.132, 0.093), ymat(step / 2))
    else:
        arch.band((0, 0, radius), bottom, y[0] + 0.02, 0.051, 0.041, M.Pearl, 5)
    block = arch.array()
    for i in range(bays):
        b.place(block, rot=ymat(i * step))


def _lantern(b, at, height, count):
    # Pinions wrap around the glowing upper lantern, above the cupola.
    frame = Stone()
    frame.tube(
        [(0, at - 0.02, 0.185), (0, at + 0.36 * height, 0.226),
         (0, at + 0.82 * height, 0.202), (0, at + height, 0.176)],
        [0.038, 0.024, 0.022, 0.037], M.Bronze, 5,
    )
    metal = frame.array()
    for i in range(count):
        b.place(metal, rot=ymat(i * tau / count))


@lru_cache(None)
def spire(kind=0, lod=0, teal=True):
    # Heights in tower radii. The lens sees the underside of most cupolas,
    # hence all the projecting eaves and dark soffits.
    b = Stone()
    # Do not tie window size or tile pitch to the tessellation density.
    bays = (14 if kind == 0 else 10) if lod == 0 else 8
    n = 4 * bays if lod == 0 else 24 if lod == 1 else 12
    tiles = bays if lod < 2 else 4

    def cyl(y, h, r, r1, m, a=1.0, cols=1.0):
        b.band(O, y, h, r, r1, m, n, ao=a, cols=cols)

    def over(y, r, m=M.Gold, width=0.071):
        if lod == 0:
            cornice(b, y, r, m, n, width)
        else:
            b.lathe(
                O,
                [
                    (y - width, r * 0.82, 0.62),
                    (y, r, 1.0),
                    (y + 0.74 * width, r, 0.98),
                    (y + width, r * 0.8, 0.74),
                ],
                m,
                n,
            )

    base = 1.25 if kind == 0 else 1.76 if kind == 1 else 1.22
    throat = 0.77 if kind != 2 else 0.684
    if lod < 2:
        cyl(-0.22, 0.18, 1.15, 1.12, M.Slate, 0.81)
        over(0.18, 1.17, M.Pearl, 0.116)
        cyl(0.24, base, 0.995, 0.97, M.Arcade, 0.945, 2 * bays if lod == 0 else 12)
        over(base, 1.088, M.Pearl, 0.10)
        b.lathe(
            O,
            [
                (base, 0.97, 0.75),
                (base + 0.15, 0.99),
                (base + 0.42, throat + 0.06),
                (base + 0.57, throat, 0.763),
            ],
            M.Enamel,
            n,
            tiles,
        )
        low = base + 0.57
        over(low, 0.91)
    else:
        low = 0.0
    h = 3.72 if kind == 0 else 5.75 if kind == 1 else 2.83
    if kind == 1 and lod < 2:
        y = (low + h) * 0.47
        cyl(low, y, throat, throat - 0.031, M.Arcade, 1.0, bays)
        cyl(y, y + 0.19, throat, throat, M.Pearl)
        over(y, 0.826, M.Gold)
        low = y + 0.19
    cyl(
        low,
        h,
        throat,
        throat - 0.016,
        M.Window if lod == 0 else M.Arcade,
        1.0,
        8 if lod == 2 else bays,
    )
    if lod < 2:
        _loggia(b, throat, low, h, bays, lod == 0)
    if lod == 0:
        count = bays
        b.band(O, 0.297, 0.342, 1.023, 1.023, M.DeepGold, n)
        b.band(O, base - 0.157, base - 0.087, 1.005, 1.018, M.Gold, n)
        common = Stone()
        common.lathe(
            (0, 0, throat),
            [
                (low, 0.079, 0.72),
                (low + 0.13, 0.078),
                (low + 0.17, 0.052),
                (h - 0.26, 0.049),
                (h - 0.14, 0.074),
                (h - 0.05, 0.085, 0.74),
            ],
            M.Pearl,
            9,
        )
        common.band((0, 0, throat), h - 0.25, h - 0.196, 0.070, 0.070, M.Gold, 6)
        if kind in (0, 1):
            common.lathe(
                (0, 0, throat),
                [
                    (low - 0.19, 0.135, 0.71),
                    (low - 0.10, 0.13),
                    (low + 0.064, 0.112),
                    (low + 0.34, 0.007),
                ],
                M.Gold,
                5,
            )
        # Carved pilasters between paired bays on the ground storey.
        common.lathe(
            (0, 0, 0.992),
            [(0.20, 0.085), (0.42, 0.065), (0.49, 0.042), (base - 0.22, 0.034),
             (base - 0.114, 0.071), (base, 0.089, 0.78)],
            M.Pearl, 7,
        )
        a = common.array()
        for i in range(count):
            b.place(a, rot=ymat(i * tau / count))
    over(h, 0.90, M.Limestone, 0.14)
    top = h + 0.21
    cyl(h, top, 0.858, 0.858, M.Bronze)
    over(top, 0.99, M.Gold, 0.086)
    if kind == 0:
        roof = [
            (0, 0.924, 0.73),
            (0.196, 1.064, 0.84),
            (0.54, 1.11, 0.97),
            (0.786, 1.076, 1.0),
            (1.026, 0.966, 1.0),
            (1.26, 0.72, 1.0),
            (1.5, 0.347, 0.972),
            (1.72, 0.178, 0.87),
        ]
    elif kind == 1:
        roof = [
            (0, 1.0, 0.79),
            (0.31, 0.754, 0.95),
            (1.68, 0.393, 1.0),
            (3.06, 0.138, 1.0),
            (3.32, 0.09, 0.99),
        ]
    else:
        roof = [
            (0, 1.0, 0.82),
            (0.28, 0.743, 0.94),
            (0.77, 0.615, 1.0),
            (1.23, 0.265, 0.99),
            (1.564, 0.095, 0.92),
        ]
    roof = _roof_profile(roof, (4, 2, 1)[lod])
    end = top + roof[-1][0]
    b.lathe(
        O,
        [(j + top, r, a, j / roof[-1][0]) for j, r, a in roof],
        M.Enamel if teal else M.Violet,
        n,
        tiles,
    )
    if lod < 2:
        for a in np.linspace(0, tau, tiles, endpoint=False):
            b.tube(
                [radial(a, c + 0.012, j + top) for j, c, _ in roof],
                0.018 if kind == 0 else 0.014,
                M.Gold,
                6 if lod == 0 else 4,
                ref=radial(a + pi / 2),
            )
    if lod == 0:
        over(end, 0.228, M.Gold)
        _lantern(b, end, 0.38, 6)
        cyl(end, end + 0.38, 0.145, 0.16, M.Light)
        over(end + 0.38, 0.25, M.Gold)
        b.orb([0, end + 0.56, 0], [0.13, 0.235, 0.13], M.Crystal, 16, 9)
        b.lathe(O, [(end + 0.56, 0.091), (end + 0.77, 0.114), (end + 1.57, 0.006)], M.Gold, 8)
        if kind == 0:
            for a in np.linspace(0.1, tau + 0.1, 4, endpoint=False):
                b.lathe(
                    radial(a, 0.998),
                    [(top - 0.32, 0.078), (top - 0.12, 0.11), (top + 0.01, 0.139), (top + 0.41, 0.004)],
                    M.Gold,
                    10,
                )
    else:
        b.lathe(
            O,
            [(end - 0.06, 0.119), (end + 0.12, 0.17), (end + 0.19, 0.08), (end + 0.91, 0.004)],
            M.Gold,
            6,
        )
    return b.array()


def _spandrel(block, depth, side):
    # The spandrel and keystone are modelled in span-width units. Raised
    # stone ribs and teardrop pendants remain legible against bright clouds.
    z = side * (depth * 0.5 + 0.014)
    seat = np.array([0.0, -0.063, z])
    block.orb(seat, [0.082, 0.135, 0.035], M.Bronze, 16, 8)
    block.orb(seat + [0, 0, side * 0.023], [0.061, 0.102, 0.029], M.Crystal, 12, 6, facets=True)
    # A double pointed bezel around the cabochon, with a faceted finial.
    for s in (-1, 1):
        block.tube(
            [[s * px, py, z + side * 0.032] for px, py in
             [(0, -0.211), (0.056, -0.155), (0.071, -0.09), (0.067, -0.024),
              (0.044, 0.007), (0, 0.061)]],
            [0.012, 0.008, 0.009, 0.010, 0.007, 0.013], M.Gold, 6, ref=[0, 0, 1],
        )
        # Broad, arcing wings echo the central gate. They spring from the
        # bezel and turn up to meet the rim of the roadway.
        path = [(0.073, -0.096), (0.130, -0.087), (0.201, -0.101),
                (0.264, -0.117), (0.312, -0.110), (0.353, -0.075), (0.365, -0.034)]
        block.tube(
            [[s * x, y, z] for x, y in path],
            [0.013, 0.012, 0.010, 0.011, 0.012, 0.012, 0.018],
            M.Pearl, 6, ref=[0, 0, 1],
        )
        block.place(crystal_shard(6), (s * 0.316, -0.170, z),
                    [0.046, 0.052, 0.037], paint={M.Crystal: M.DeepGold})
    block.place(crystal_shard(6), (0, -0.236, z + side * 0.032),
                [0.043, 0.039, 0.043], paint={M.Crystal: M.Light})


def span(b, origin, side, width, y, arch, base, depth=1.0, n=14, rich=False):
    # One arch spans from x=-width/2 to +width/2; side is bridge tangent.
    fwd = np.cross(side, [0.0, 1.0, 0.0])
    o = np.array(origin)
    t = np.linspace(-pi / 2, pi / 2, n + 1)
    k = np.sin(t)
    pts = o + side * (0.433 * width * k[:, None])
    pts[:, 1] += y - base - arch * (1.0 - np.cos(t)) - 0.102 * arch * (np.abs(k) ** 0.75)
    crown = pts.copy()
    crown[:, 1] = o[1] + y
    rim = pts.copy()
    rim[:, 1] += 0.063 * width
    if rich:
        panel = Stone()
        for s in (-1, 1):
            _spandrel(panel, depth / width, s)
        basis = np.column_stack([side, [0, 1, 0], fwd])
        b.place(panel, o + [0, y, 0], width, basis)
    a = np.array([0.65, 0.85, 0.982])[:, None] * np.ones(n + 1)
    for s in [1, -1]:
        pos = np.stack([pts, rim, crown]) + s * fwd * depth * 0.5
        b.grid(pos[:, ::s], M.Mosaic, ao=a)
        if rich or s == 1:
            b.tube(
                rim + s * fwd * depth * 0.51,
                width * (0.018 if rich else 0.010),
                M.Gold,
                7 if rich else 4,
                ref=fwd,
            )
        if rich:
            b.tube(pts + s * fwd * depth * 0.51, width * 0.012, M.Pearl, 7, ref=fwd)
            # Vary the depth of the facing stones, keeping the mosaic visible
            # through each recessed mortar joint.
            for i in range(0, n, 2):
                inset = 0.012 * width
                a0, a1 = pts[i], pts[i + 1]
                contour = a0 + np.array([0.16, 0.84])[:, None] * (a1 - a0)
                lip = contour + s * fwd * (0.5 * depth + 0.006 * width)
                facing = np.stack((lip + [0, inset, 0], lip + [0, 0.045 * width, 0]))
                b.grid(facing[:, ::s], M.Limestone, ao=0.87)
    b.grid(np.stack([pts - fwd * depth * 0.5, pts + fwd * depth * 0.5]), M.Slate, ao=0.72)


@lru_cache(None)
def crystal_shard(rays=5):
    b = Stone()
    b.lathe(
        O,
        [(-1.0, 0.002, 0.63), (-0.21, 0.31, 0.88), (0.10, 0.41, 1.0), (0.74, 0.306, 1.0), (1.0, 0.002)],
        M.Crystal,
        rays,
        smooth=False,
    )
    return b.array()


def compass(b, at, r, rot, detail=1):
    # A gold meridian with enamel diamond hour marks.
    n = 176 if detail else 58
    b.ring(at, r, 0.011 * r, M.Gold, rot, n, 7)
    b.ring(at, 0.949 * r, 0.006 * r, M.Bronze, rot, n, 6)
    b.ring(at, 0.997 * r, 0.004 * r, M.Light, rot, n, 4)
    for i in range(16 if detail else 8):
        a = tau * i / (16 if detail else 8)
        rr = rot @ ymat(a)
        pos = at + rr @ np.array([0, 0, r * 0.973])
        b.place(
            crystal_shard(),
            pos,
            r * (0.097 if i % 4 else 0.145),
            rr @ xmat(pi / 2),
            paint={M.Crystal: M.Gold if i % 4 else M.ArcLight},
        )
    if detail:
        # The four cardinal stones sit in pierced gold settings. All lengths
        # are relative to the wheel so the same casting fits each court.
        for i in range(4):
            rr = rot @ ymat(i * pi / 2)
            pivot = at + rr @ np.array([0, 0, r * 0.973])
            b.ring(pivot, 0.077 * r, 0.008 * r, M.Gold, rr, 28, 6)
            for s in (-1, 1):
                bow = [[s * x, 0, z] for x, z in
                       [(0, 0.16), (0.045, 0.097), (0.086, 0.065),
                        (0.143, 0.041), (0.165, 0.012)]]
                b.tube(np.asarray(bow) @ rr.T * r + pivot, 0.006 * r, M.Gold, 5,
                       ref=rr @ [0, 1, 0])
        b.ring(at, r * 1.037, 0.0043 * r, M.Pearl, rot, n, 4, (-0.5, 1.36))
        b.ring(at, r * 1.037, 0.0043 * r, M.Pearl, rot, n, 4, (pi - 0.5, pi + 1.36))


@lru_cache(None)
def tree_data(seed, strong=0):
    rng = np.random.default_rng(seed)
    b = Stone()
    b.tube(
        [[0, -0.23, 0], [0.025, 0.28, 0.03], [-0.056, 0.59, -0.034], [0.064, 0.9, 0]],
        [0.10, 0.077, 0.049, 0.015],
        M.Slate,
        5,
    )
    p = M.Pine if strong else M.Petal
    for k in range(6):
        a = rng.uniform(-0.4, 0.4) + k * 2.4
        h = 0.78 + 0.082 * k
        reach = 0.473 - k * 0.052
        tip = radial(a, reach, h)
        if k < 4:
            b.tube(
                [[-0.02, 0.36, 0.01], radial(a, reach * 0.62, h - 0.29), tip],
                [0.041, 0.032, 0.012],
                M.Slate,
                4,
            )
        colour = M.Olive if strong and k > 3 else M.Blossom if not strong and k > 2 else p
        b.orb(tip, [0.32, 0.238, 0.33] * rng.uniform(0.82, 1.22, 3), colour, 8, 5, ao=0.74 + k * 0.059)
        if k % 2:
            b.orb(
                tip + radial(a, 0.18, 0.091), [0.275, 0.187, 0.249], colour, 6, 4, ao=0.88 + k * 0.038
            )
    return b.array()


def _outcrops(b, rings, radius, height, seed, detail):
    """Rock buttresses leave the larger shelves and hanging shards exposed."""
    # Keep a separate random stream so the original crest, trees, outposts
    # and cascades remain in precisely the same places.
    rng = np.random.default_rng(20221 + seed)
    n = len(rings[0]) - 1
    for j in range(20 if detail == 0 else 10):
        i = (round(n * j / (20 if detail == 0 else 10)) + int(rng.integers(-1, 2))) % n
        start = rings[6][i]
        center = rings[5][i]
        below = rings[4][i]
        # Carved faces travelling across three strata of the island.
        normal = unit(start * [1.0, 0.0, 1.0])
        across = np.cross([0, 1, 0], normal)
        width = rng.uniform(0.064, 0.115) * radius
        tip = below - [0, height * rng.uniform(0.03, 0.19), 0]
        points = []
        for at, w, bevel in [(tip, 0.18, -0.12), (below, 0.67, 0.34),
                             (center, 1.0, 0.61), (start, 0.85, 0.20)]:
            points.append([
                at + width * (across * x * w + normal * (z * w + bevel))
                for x, z in [(-1, -1.25), (-0.65, 0.06), (0.12, 0.30), (0.57, 0.19), (1, -1.25)]
            ])
        b.grid(np.asarray(points), M.Rock if j % 3 == 0 else M.Schist,
               ao=np.array([0.61, 0.77, 0.95, 0.79])[:, None], flat=True)


def _fountain(b, direction, width, radius, height):
    # Two raised stone cheeks contain the lip of the waterfall. The middle
    # stays clear and allows light to pass through the original curtain.
    spout = Stone()
    half = 1.31 * width
    for sign in (-1, 1):
        x = sign * half
        spout.box([x, -0.034 * height, 0.009 * radius],
                  [0.31 * width, 0.094 * height, 0.231 * radius], M.Limestone, 0.91)
        spout.tube(
            [[x, h * height, z * radius] for h, z in
             [(0.015, -0.11), (0.028, -0.036), (0.026, 0.078),
              (0.006, 0.124), (-0.036, 0.15), (-0.078, 0.162)]],
            width * np.array([0.11, 0.13, 0.15, 0.19, 0.15, 0.066]),
            M.Gold, 6, ref=[1, 0, 0],
        )
        spout.place(crystal_shard(6), [x, 0.042 * height, 0.081 * radius],
                    [0.32 * width, 0.054 * height, 0.32 * width])
    b.place(spout, radial(direction, 0.87 * radius), rot=ymat(direction))


@lru_cache(None)
def _gallery():
    """A covered walk around each central courtyard, open above the sill."""
    wing = Stone()
    wing.box((0, 0.122, 0.710), (0.302, 0.069, 0.078), M.Limestone, 0.88)
    wing.box((0, 0.153, 0.715), (0.302, 0.011, 0.081), M.Gold)
    for x in [-0.137, 0.0, 0.137]:
        wing.lathe(
            [x, 0, 0.726], [(0.147, 0.018), (0.164, 0.019),
                           (0.185, 0.012), (0.252, 0.011), (0.271, 0.021)],
            M.Marble, 7,
        )
    theta = np.linspace(-pi / 2, pi / 2, 11)
    for sign in [-1, 1]:
        path = [[0.0685 * (sign + sin(t)), 0.204 + 0.063 * cos(t), 0.728] for t in theta]
        wing.tube(path, 0.013, M.Pearl, 6, ref=[0, 0, 1])
    wing.box((0, 0.28, 0.729), (0.312, 0.027, 0.079), M.Enamel)
    wing.box((0, 0.294, 0.729), (0.326, 0.010, 0.086), M.Gold)
    return wing.array()


def mountain(b, seed, radius, height, count, detail, falls=()):
    rng = np.random.default_rng(seed)
    n = 82 if detail == 0 else 47 if detail == 1 else 25
    angle = np.linspace(0.0, tau, n + 1)
    rad0 = radius * (
        0.94
        + 0.05 * np.sin(3 * angle + 1)
        + 0.048 * np.cos(5 * angle + seed)
        + 0.035 * np.sin(11 * angle)
    )
    rim = rad0 * (1.0 + rng.uniform(-0.045, 0.038, n + 1))
    rim[-1] = rim[0]
    breaks = [
        (1, 0.002),
        (0.86, 0.179),
        (0.60, 0.393),
        (0.56, 0.566),
        (0.43, 0.596),
        (0.32, 0.757),
        (0.23, 0.92),
        (0.095, 0.978),
        (0.056, 0.988),
        (0.0, 0.947),
    ]
    rings = []
    turb = rng.uniform(-1.0, 1.0, n + 1)
    for j, (level, sz) in enumerate(breaks):
        rr = rim * sz * (1 + rng.uniform(-0.076, 0.055, n + 1))
        y = -level * height * (1.0 + turb * 0.188 + rng.uniform(-0.046, 0.046, n + 1))
        ph = angle + 0.092 * level
        ring = np.stack([rr * np.sin(ph), y, rr * np.cos(ph)], axis=1)
        ring[-1] = ring[0]
        rings.append(ring)
    for j in range(1, len(rings)):
        tone = [M.Schist, M.Rock, M.Schist, M.Rock, M.Rock, M.Schist, M.Pine, M.Grass, M.Grass][j - 1]
        b.grid(np.stack(rings[j - 1 : j + 1]), tone, ao=rng.uniform(0.67, 1.07, (2, n + 1)), flat=True)
    b.grid(np.stack([rings[-1], rings[-1] * 0.001]), M.Grass, wrap=True)
    for i in range(count):
        a = rng.uniform(0.0, tau)
        x = radial(a, radius * rng.uniform(0.38, 0.825), -height * rng.uniform(0.18, 0.34))
        length = rng.uniform(0.16, 0.53) * height
        b.lathe(
            x,
            [
                (-length, radius * 0.002, 0.74),
                (-0.57 * length, radius * 0.052, 0.81),
                (-0.31 * length, radius * 0.093, 0.83),
                (0, radius * 0.166, 0.82),
                (0.14 * length, radius * 0.002, 0.65),
            ],
            M.Schist if i % 3 else M.Rock,
            8 if detail < 2 else 5,
            smooth=False,
        )
        if i % 4 == 1 and detail < 2:
            b.place(
                crystal_shard(),
                x + radial(a, 0.03 * radius, -height * 0.29),
                length * 0.65,
                ymat(a) @ xmat(-0.138),
            )
    for ii in range(15 if detail == 0 else 8 if detail == 1 else 0):
        a = rng.uniform(0.0, tau)
        r = rad0[int(a / tau * n)]
        pos = radial(a, r * 0.963, -height * 0.063)
        hh = rng.uniform(0.055, 0.26) * height
        b.lathe(
            pos,
            [
                (-hh, 0.001, 0.55),
                (-hh * 0.23, radius * 0.042, 0.84),
                (0.012 * height, radius * 0.105, 0.97),
            ],
            M.Pine,
            6,
            smooth=False,
        )
    if detail < 2:
        _outcrops(b, rings, radius, height, seed, detail)
    for j, q in enumerate(falls):
        width = 0.101 * radius if j == 0 else 0.061 * radius
        stem = radial(q, 0.87 * radius, 0.0)
        if detail < 2:
            _fountain(b, q, width, radius, height)
        u = np.linspace(-1.0, 1.0, 17 if detail < 2 else 9)
        layers = [
            (-0.013, 0.03, 0.66),
            (0.029, 0.015, 1.0),
            (0.104, 0.008, 1.18),
            (0.151, -0.019, 0.98),
            (0.189, -0.095, 1.0),
            (0.234, -0.31, 1.0),
            (0.359, -1.13, 0.91),
            (0.53, -2.42, 1.51),
            (0.72, -3.81, 2.01),
        ]
        pts = []
        uv = []
        for r0, y, c in layers:
            line = np.array(
                [
                    stem
                    + radial(q, radius * (r0 + 0.006 * sin(12 * v)), y * height)
                    + radial(q + pi / 2, v * width * c)
                    for v in u
                ]
            )
            pts.append(line)
            uv.append(np.stack([u * 0.5 + 0.5, u * 0 - y], 1))
        b.grid(np.stack(pts), M.Cascade, np.stack(uv))
    if detail < 2:
        pos = (0, -height * 0.85, 0)
        b.place(crystal_shard(8), pos, height * 0.49, ymat(0.4))
        b.ring(pos, 0.284 * radius, 0.013 * radius, M.Gold, xmat(0.084), 64, 5)
        b.ring(pos, 0.332 * radius, 0.008 * radius, M.ArcLight, xmat(0.084), 72, 5)


def island(seed, detail=0, main=0, falls=(), garden=False):
    # Unit radius island. The heavy centre tower is bracketed with smaller
    # octagonal belvederes and an outer ring of flowering courtyards.
    rng = np.random.default_rng(seed)
    b = Stone()
    height = rng.uniform(0.69, 1.21)
    mountain(b, seed, 1.0, height, [26, 12, 7][detail], detail, falls)
    if garden:
        b.place(spire(2, 1, False), [0.15, 0, -0.2], 0.163)
        for i in range(9):
            pos = radial(i * 2.4, rng.uniform(0.23, 0.93))
            b.place(tree_data(i, i % 3 == 0), pos, rng.uniform(0.17, 0.46), ymat(i))
        return b
    b.lathe(
        O,
        [(-0.11, 0.758, 0.76), (0.058, 0.695, 0.93), (0.087, 0.694, 1.0), (0.102, 0.012, 0.86)],
        M.Limestone,
        64 if detail < 2 else 31,
    )
    b.place(
        spire(main, detail),
        [0, 0.093, -0.053],
        (0.267 if main == 0 else 0.198 if main == 1 else 0.238) * rng.uniform(0.938, 1.21),
    )
    for k in range([7, 5, 3][detail]):
        q = 2.4 * k + 0.38
        pos = radial(q, rng.uniform(0.302, 0.606), 0.048)
        kind = int(rng.choice([0, 1, 1, 2, 2]))
        b.place(spire(kind, min(2, detail + 1), k % 3 != 2), pos, rng.uniform(0.087, 0.149), ymat(k))
    if detail == 0:
        for i in range(12):
            a = tau * i / 12
            block = Stone()
            block.place(_gallery())
            block.box((0, 0.135, 0.59), (0.29, 0.275, 0.22), M.Arcade, ao=0.84)
            block.box((0, 0.279, 0.59), (0.323, 0.052, 0.25), M.Gold)
            b.place(block, rot=ymat(a))
            b.place(spire(2, 2), radial(a + 0.246, 0.625), rng.uniform(0.067, 0.114))
        for k in range(14):
            a = tau * k / 14 + 0.1
            b.place(spire(int(rng.choice([1, 2])), 2), radial(a, 0.84), rng.uniform(0.045, 0.079))
    if detail < 2:
        for k in range(21 if detail == 0 else 9):
            pos = radial(k * 2.4, rng.uniform(0.675, 0.888))
            b.place(tree_data(k % 5, int(k % 3 != 0)), pos, rng.uniform(0.063, 0.176), ymat(k))
    return b
