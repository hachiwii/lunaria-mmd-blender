"""Curved wind-trained trunks and cascading inflorescences for the outer court."""

from gild import *


def _branch(b, nodes, radii, sides, samples, material=M.Slate):
    """Interpolate through the branch junctions and carry a fluted section up the limb."""
    nodes = np.asarray(nodes)
    tangent = np.gradient(nodes, axis=0)
    i = np.repeat(np.arange(len(nodes) - 1), samples)
    t = np.tile(np.arange(samples) / samples, len(nodes) - 1)[:, None]
    step = nodes[i + 1] - nodes[i]
    center = nodes[i] + step * t * t * (3 - 2 * t)
    center += t * (1 - t) * ((1 - t) * tangent[i] - t * tangent[i + 1])
    center = np.vstack([center, nodes[-1]])
    radius = np.interp(np.arange(len(center)) / samples, np.arange(len(nodes)), radii)
    axis = unit(np.gradient(center, axis=0))
    side = np.empty_like(axis)
    side[0] = unit(np.cross(axis[0], np.eye(3)[np.argmin(abs(axis[0]))]))
    for j in range(1, len(axis)):
        prev = side[j - 1]
        side[j] = unit(prev - axis[j] * np.dot(axis[j], prev))
    across = np.cross(axis, side)
    a = np.linspace(0, tau, sides + 1)
    v = np.linspace(0, 1, len(center))[:, None]
    groove = np.cos(4 * a + 1.9 * v) if sides >= 10 else np.cos(2 * a + v)
    normals = side[:, None] * np.cos(a)[:, None] + across[:, None] * np.sin(a)[:, None]
    sections = center[:, None] + normals * (radius[:, None] * (1 + 0.072 * groove))[..., None]
    b.grid(sections, material, n=normals, ao=0.96 + 0.11 * groove, wrap=True)


def _mass(b, p, size, shade, hue, phase, lobes, levels):
    """A scalloped, irregular envelope under the outer leaves or petals."""
    a = np.linspace(0, tau, lobes + 1)
    v = np.linspace(-1.49, 1.49, levels + 1)[:, None]
    belt = np.cos(v)
    scallop = 0.13 * np.sin(3 * a + phase + v) + 0.095 * np.cos(4 * a - phase - 2 * v)
    r = belt * (1 + belt * scallop)
    h = np.sin(v) + 0.155 * belt * np.sin(3 * a + phase)
    xyz = np.stack((r * np.sin(a), h, r * np.cos(a)), axis=2)
    b.grid(xyz * size + p, hue, ao=shade * (0.95 + 0.10 * h + 0.13 * scallop), wrap=True)


def _frame(normals, roll):
    """Return oriented orthogonal bases for flowers facing any direction."""
    ref = np.eye(3)[np.argmin(np.abs(normals), axis=1)]
    x = unit(np.cross(ref, normals))
    y = np.cross(normals, x)
    across = x * np.cos(roll)[:, None] + y * np.sin(roll)[:, None]
    return across, np.cross(normals, across)


def _rosettes(b, flowers, rng):
    """Cupped five-petal cherry blossoms with cleft tips and a raised heart."""
    pos, dirs, widths = map(np.asarray, zip(*flowers))
    count = len(pos)
    dirs = unit(dirs)
    x, y = _frame(dirs, rng.uniform(0, tau, count))
    theta = np.arange(5) * tau / 5 + rng.normal(0, 0.056, (count, 5))
    axes = x[:, None] * np.cos(theta)[..., None] + y[:, None] * np.sin(theta)[..., None]
    u = axes * widths[:, None, None] * rng.uniform(0.83, 1.09, (count, 5, 1))
    v = np.cross(dirs[:, None], u)
    w = dirs[:, None] * widths[:, None, None] * rng.uniform(0.60, 1.36, (count, 5, 1))
    # The final vertex is the bowl of each petal. The eight perimeter vertices
    # turn up on the outer edge, leaving a shallow notch between the two lobes.
    r, s, z = np.array([
        [0.03, 0.00, 0.01], [0.39, -0.28, 0.11], [0.78, -0.38, 0.22],
        [1.00, -0.19, 0.29], [0.87, 0.00, 0.19], [0.99, 0.19, 0.32],
        [0.77, 0.39, 0.23], [0.42, 0.27, 0.11], [0.61, 0.00, 0.07],
    ]).T
    offset = u[:, :, None] * r[:, None] + v[:, :, None] * s[:, None] + w[:, :, None] * z[:, None]
    petals = pos[:, None, None] + offset
    normal = unit(
        dirs[:, None, None]
        - axes[:, :, None] * (0.67 * r - 0.14)[:, None]
        - np.cross(dirs[:, None], axes)[:, :, None] * (1.7 * s)[:, None]
    )
    j = np.arange(8)
    fan = np.stack([np.full_like(j, 8), j, (j + 1) % 8], axis=1)
    tris = fan + np.arange(count * 5)[:, None, None] * 9
    hue = rng.choice([M.Petal, M.Blossom], count, p=[0.65, 0.35])
    b.add(
        petals, tris, np.repeat(hue, 45),
        ao=np.tile(0.87 + 0.17 * r, 5 * count), n=normal.reshape(-1, 3),
    )
    a = np.arange(8) * tau / 8
    heart = 0.18 * (x[:, None] * np.cos(a)[:, None] + y[:, None] * np.sin(a)[:, None])
    rim = heart + 0.08 * dirs[:, None]
    center = np.concatenate([rim, 0.18 * dirs[:, None]], axis=1)
    b.add(
        pos[:, None] + widths[:, None, None] * center,
        fan + np.arange(count)[:, None, None] * 9, M.Pearl,
        ao=0.91, n=np.repeat(dirs, 9, axis=0),
    )


def _sprays(b, leaves):
    """Folded lanceolate leaves gathered in sprays rather than spherical beads."""
    starts, tips, facing, hues = map(np.asarray, zip(*leaves))
    axis = tips - starts
    side = unit(np.cross(facing, axis)) * np.linalg.norm(axis, axis=1, keepdims=True)
    up = unit(np.cross(axis, side))
    distance, breadth, lift = np.array([
        [0, 0, 0], [0.32, -0.19, 0.04], [0.32, 0, 0.13], [0.32, 0.19, 0.04],
        [0.68, -0.16, -0.01], [0.68, 0, 0.07], [0.68, 0.16, -0.01], [1.0, 0, -0.14],
    ]).T
    p = starts[:, None] + axis[:, None] * distance[:, None] + side[:, None] * breadth[:, None]
    p += up[:, None] * (np.linalg.norm(axis, axis=1)[:, None] * lift)[..., None]
    n = unit(
        up[:, None] + unit(side)[:, None] * (2.4 * breadth)[:, None]
        + unit(axis)[:, None] * (distance - 0.40)[:, None]
    )
    faces = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 5],
                      [2, 5, 3], [3, 5, 6], [4, 7, 5], [5, 7, 6]])
    b.add(
        p, faces + 8 * np.arange(len(leaves))[:, None, None], np.repeat(hues, 8),
        ao=np.tile(0.78 + 0.32 * distance, len(leaves)), n=n.reshape(-1, 3),
    )


def blossom(seed):
    r = np.random.default_rng(seed)
    uni = r.uniform
    b = Stone()
    detail = np.random.default_rng(seed + 61807)
    flowers, leaves = [], []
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
    _branch(b, trunk, [0.057, 0.038, 0.034, 0.023, 0.021, 0.017, 0.009], 16, 4)
    for k in range(5):
        a = k * tau / 5 + 0.22
        _branch(
            b, [trunk[1] * 0.68, radial(a, 0.052, 0.016), radial(a + 0.15, 0.137, -0.004)],
            [0.023, 0.018, 0.002], 6, 3,
        )
    for k in range(7):
        a = k * 2.4
        reach = uni(0.13, 0.36)
        base = trunk[1 + (k % 5)]
        end = base + radial(a, reach, uni(0.079, 0.189))
        mid = base + radial(a + 0.27, reach * 0.56, uni(0.006, 0.086))
        # The last limb runs through all four twig junctions.
        fork = mid + 0.27 * (end - mid)
        _branch(
            b, [base, base + 0.51 * (mid - base) + [0, 0.03, 0], mid, fork, end],
            [0.019, 0.015, 0.010, 0.008, 0.003], 9, 3,
        )
        for t in range(4):
            p = mid + (end - mid) * (0.27 + 0.17 * t)
            dest = end + radial(a + uni(-1.7, 1.7), uni(0.05, 0.18), uni(-0.021, 0.071))
            _branch(
                b, [p, 0.52 * p + 0.48 * dest + [0, 0.025, 0], dest],
                [0.008, 0.005, 0.0016], 5, 2,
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
        _mass(b, dest, rad * np.array([0.705, 0.419, 0.676]),
              uni(0.888, 1.03), M.Petal, detail.uniform(0, tau), 11, 6)
        # Smaller blossoms sit under the crown, where otherwise the smooth
        # underside of the core would be visible in the low-angle lenses.
        phase = detail.uniform(0, tau)
        for j in range(4):
            angle = phase + j * 2.40
            toward = unit(radial(angle, 1.0, detail.uniform(-0.75, 0.85)))
            at = dest + rad * toward * [0.87, 0.62, 0.87]
            flowers.append((at, toward, detail.uniform(0.019, 0.036)))
            tip = dest + radial(angle + 0.38, rad * 1.08, -0.26 * rad)
            leaves.append((0.54 * dest + 0.46 * tip, tip, toward + [0, 1, 0], M.Olive))
    for dest, h in falls:
        n = round(h * 134.0)
        d = np.linspace(0.0, 1.0, n)
        # A bowed stem traces the center of the pendant raceme.
        end = np.array([uni(-0.07, 0.07), -h, uni(-0.07, 0.07)])
        stem = dest + d[:, None] * end
        stem[:, 0] += 0.014 * np.sin(pi * d)
        p = stem + r.normal(size=(n, 3)) * (0.011 - 0.006 * d[:, None])
        _branch(b, stem[np.linspace(0, n - 1, 5, dtype=int)], np.linspace(0.0032, 0.001, 5), 4, 1, M.Petal)
        for j in (n // 3, 2 * n // 3):
            flowers.append((p[j], radial(detail.uniform(0, tau), 1, -0.4), 0.014))
        xs.append(p)
        radii.append(uni(0.010, 0.028, n) * (1.0 - d * 0.62))
        brightness.append(0.766 + d * 0.133)
        hues.append(0.46 + 0.074 * d)
    p = np.vstack(xs)
    rad = np.hstack(radii)
    n = unit(r.normal(size=p.shape))
    # Scatter a second tier tangentially over the lower canopy. The 4K
    # upward views can otherwise see broad bare patches between blossoms.
    low = np.random.default_rng(seed + 8301)
    count = 22
    angle = low.uniform(0, tau, (len(clusters), 1)) + 2.4 * np.arange(count)
    h = np.linspace(-0.94, 0.16, count) + low.uniform(-0.032, 0.032, angle.shape)
    belt = np.sqrt(1.0 - h * h)
    direction = np.stack([belt * np.sin(angle), h, belt * np.cos(angle)], axis=2)
    centers, sizes = map(np.asarray, zip(*clusters))
    base = centers[:, None] + sizes[:, None, None] * direction * [0.81, 0.49, 0.79]
    p = np.vstack([p, base.reshape(-1, 3)])
    rad = np.hstack([rad, (sizes[:, None] * low.uniform(0.18, 0.345, angle.shape)).ravel()])
    normals = direction * [0.90, 1.38, 0.90] + low.normal(0, 0.21, direction.shape)
    n = np.vstack([n, unit(normals.reshape(-1, 3))])
    brightness.append((0.92 + 0.091 * h + low.uniform(-0.044, 0.061, angle.shape)).ravel())
    hues.append(low.uniform(0.16, 0.92, angle.size))
    x = unit(np.cross(n, [0.0, 1.0, 0.0]))
    y = np.cross(n, x)
    # A shallow cup instead of a flat quad keeps each flower visible on
    # glancing views. The five-lobed cutout and gradient use the original UVs.
    v = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [0, 0]])
    petals = p[:, None] + rad[:, None, None] * (x[:, None] * v[:, 0, None] + y[:, None] * v[:, 1, None])
    petals[:, 4] -= n * rad[:, None] * 0.275
    fan = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    tri = np.arange(len(n))[:, None, None] * 5 + fan
    # The third normal component is a dye strength on these tiny cards.
    n[:, 2] = np.copysign(np.hstack(hues), n[:, 2])
    b.add(
        petals, tri, M.Veil, np.tile(0.5 + 0.5 * v, (len(n), 1)),
        np.repeat(np.hstack(brightness), 5), np.repeat(unit(n), 5, axis=0),
    )
    _rosettes(b, flowers, detail)
    _sprays(b, leaves)
    return b


def _planter(b):
    """Fluted hanging bowl with an enamel skirt, pearl lip and gold cloisons."""
    b.lathe(
        O,
        [
            (-0.791, 0.010, 0.71),
            (-0.567, 0.047, 0.90),
            (-0.40, 0.069, 0.85),
            (-0.29, 0.176, 0.82),
            (-0.12, 0.323, 0.89),
            (-0.06, 0.398, 0.77),
            (-0.034, 0.434, 0.87),
            (-0.012, 0.453, 1.0),
            (0.002, 0.456, 1.0),
            (0.030, 0.430, 0.96),
            (0.044, 0.008, 0.66),
        ],
        M.Marble, 56,
    )
    b.lathe(
        O, [(-0.516, 0.069, 0.81), (-0.457, 0.107), (-0.428, 0.101), (-0.406, 0.081, 0.72)],
        M.Gold, 28,
    )
    b.lathe(
        O, [(-0.372, 0.124, 0.68), (-0.285, 0.214, 0.98), (-0.191, 0.297), (-0.136, 0.329, 0.78)],
        M.Enamel, 48, cols=12.0,
    )
    cornice(b, -0.131, 0.351, M.Pearl, 48, 0.015)
    cornice(b, -0.065, 0.421, M.Gold, 56, 0.026)
    # The rolled rim catches daylight above a darker reveal.
    b.lathe(
        O, [(0.002, 0.447, 0.65), (0.009, 0.461, 0.96), (0.023, 0.464, 1.06),
            (0.039, 0.455), (0.046, 0.442), (0.047, 0.421), (0.028, 0.405, 0.77)],
        M.Gold, 64,
    )
    for i in range(12):
        a = i * tau / 12
        # Fluted ribs follow the profile of the bowl. The gilded leaf tip
        # carries the same blue stone as the lanterns at the edge of the lake.
        _branch(
            b, [radial(a, r, y) for r, y in [
                (0.125, -0.374), (0.218, -0.285), (0.298, -0.191), (0.332, -0.143),
            ]],
            [0.007, 0.009, 0.013, 0.016], 6, 1, M.Gold,
        )
        p = radial(a, 0.441, -0.019)
        b.place(_setting(), p, rot=ymat(a))


@lru_cache(None)
def _setting():
    b = Stone()
    # Open lozenge over the lip with a low-cut opaline cabochon.
    rim = np.array([[0, -0.043, -0.023], [0.045, 0, 0.011],
                    [0, 0.039, 0.020], [-0.045, 0, 0.011]])
    axis = unit(np.roll(rim, -1, axis=0) - np.roll(rim, 1, axis=0))
    side = unit(np.cross(axis, [0, 0, 1]))
    t = np.linspace(0, tau, 6)[:, None]
    n = side[:, None] * np.cos(t) + np.cross(axis, side)[:, None] * np.sin(t)
    closed = [0, 1, 2, 3, 0]
    b.grid((rim[:, None] + 0.006 * n)[closed], M.Gold, n=n[closed])
    b.orb((0, 0, 0.013), [0.022, 0.027, 0.015], M.Verdigris, 8, 4)
    return b.array()


def grove(seed):
    b = Stone()
    _planter(b)
    rng = np.random.default_rng(seed + 181)
    # Independent streams keep the original distribution of bushes and
    # trailing vines identical for all camera angles.
    detail = np.random.default_rng(seed + 361)
    flowers, leaves = [], []
    for i in range(22):
        j = i * 2.4
        p = radial(j, rng.uniform(0.285, 0.396), 0.047)
        q = rng.uniform(0.039, 0.097)
        _mass(b, p, [q * 1.42, q * 0.83, q], 0.97, M.Pine if i % 3 else M.Olive, j, 9, 5)
        _mass(
            b, p + [0.031, 0.026, 0.021], [q * 0.87, q * 0.61, q * 0.80],
            1.02, M.Olive if i % 3 else M.Petal, j + 1.8, 8, 4,
        )
        for k in range(10):
            a = j + k * 2.4
            height = detail.uniform(0.35, 1.33)
            ray = radial(a, detail.uniform(0.82, 1.56), height)
            hue = (M.Grass, M.Olive, M.Pine)[(k + i) % 3]
            leaves.append((p + 0.40 * q * ray, p + q * ray, radial(a, 0.06, 1), hue))
        if not i % 3:
            flowers.append((p + [0.034, 0.85 * q, 0.025], radial(j, 0.73, 0.85), 0.031))
        if i % 2 == 1:
            length = rng.uniform(0.109, 0.55)
            sway = detail.uniform(-0.12, 0.12)
            vine = [p, radial(j, 0.435, 0.061), radial(j, 0.474, 0.022)]
            for s in np.linspace(0, 1, 7):
                vine.append(radial(j + sway * s, 0.478 + 0.013 * sin(pi * s), -0.021 - (length - 0.021) * s))
            _branch(b, vine, [0.048, 0.046, 0.037, *np.linspace(0.029, 0.003, 7)], 7, 1, M.Pine)
            for k, stem in enumerate(vine[3:]):
                a = j + sway * k / 6
                size = (1 - 0.092 * k) * detail.uniform(0.066, 0.086)
                for side in (-1, 1):
                    tip = stem + radial(a + 0.96 * side, size * 0.84, -size * detail.uniform(0.4, 0.87))
                    tone = M.Grass if (i + k + side) % 3 else M.Olive
                    leaves.append((stem, tip, radial(a, 1, 0.34), tone))
                if k % 3 == 0:
                    flowers.append((stem + radial(a, 0.36 * size), radial(a, 1, -0.12), 0.47 * size))
    _rosettes(b, flowers, detail)
    _sprays(b, leaves)
    b.place(blossom(seed), [0, 0.046, 0], 1.106, ymat(-0.038 + seed * 0.278))
    return b
