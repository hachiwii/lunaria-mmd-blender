"""Layout of Aeria. The audience looks north towards the Sun Gate."""

from gild import *
import sys

rad = pi / 180.0


def point(angle, radius, y):
    return radial(pi - rad * angle, radius, y)


def bridge(city, name, a, b, goal=2100.0, rich=False):
    # The two rampart platforms connect along a shallow, stepped viaduct.
    delta = b - a
    direction = unit(delta * [1, 0, 1])
    w = np.linalg.norm(delta[[0, 2]])
    count = max(2, round(w / goal))
    width = w / count
    block = Stone()
    span(
        block,
        O,
        np.array([1.0, 0.0, 0.0]),
        width,
        0.0,
        width * 0.51,
        width * 0.13,
        width * 0.18,
        14 if rich else 9,
        rich,
    )
    block.box([0.0, 0.0, 0.0], [width * 1.013, 0.044 * width, 0.24 * width], M.Pearl)
    block.box([0.0, -0.034 * width, 0.0], [width * 1.013, 0.03 * width, 0.232 * width], M.Gold)
    for k in [-1, 1]:
        block.box(
            [0.0, 0.043 * width, 0.096 * width * k], [width, 0.042 * width, 0.018 * width], M.Pearl
        )
        block.box(
            [0.0, 0.070 * width, 0.096 * width * k], [width, 0.011 * width, 0.024 * width], M.Gold
        )
    block.lathe(
        (-width * 0.5, 0, 0),
        [
            (-1.56 * width, 0.01 * width, 0.79),
            (-1.09 * width, 0.07 * width),
            (-0.83 * width, 0.093 * width),
            (-0.63 * width, 0.109 * width),
            (-0.04 * width, 0.154 * width),
            (0.17 * width, 0.129 * width),
        ],
        M.Limestone,
        8,
    )
    block.lathe(
        (-width * 0.5, 0, 0),
        [
            (-0.883 * width, 0.081 * width),
            (-0.82 * width, 0.129 * width),
            (-0.69 * width, 0.11 * width),
        ],
        M.Gold,
        8,
    )
    block.box(
        [-width * 0.5, -width * 0.299, 0.0],
        [0.147 * width, width * 0.731, width * 0.199],
        M.Pearl,
        0.86,
    )
    block.place(spire(2, 2), [-0.5 * width, 0.032 * width, 0.0], 0.149 * width)
    if rich:
        # Lantern chain below each counterweight.
        x = -0.5 * width
        block.lathe(
            (x, 0, 0),
            [
                (-1.18 * width, 0.054 * width),
                (-1.06 * width, 0.098 * width),
                (-0.975 * width, 0.074 * width),
            ],
            M.Gold,
            8,
        )
        block.lathe(
            (x, 0, 0),
            [
                (-1.84 * width, 0.001 * width),
                (-1.567 * width, 0.045 * width),
                (-1.41 * width, 0.015 * width),
            ],
            M.ArcLight,
            6,
            smooth=False,
        )
        for z in [-1, 1]:
            block.box(
                [x, -width * 0.26, 0.128 * width * z],
                [0.128 * width, 0.50 * width, 0.022 * width],
                M.Enamel,
            )
            for dx in [-1, 1]:
                block.box(
                    [x + 0.068 * width * dx, -width * 0.26, 0.128 * width * z],
                    [0.016 * width, 0.50 * width, 0.028 * width],
                    M.Gold,
                )
            for i in range(9):
                block.box(
                    [width * (i - 4) / 9, 0.04 * width, 0.097 * width * z],
                    [0.021 * width, 0.09 * width, 0.025 * width],
                    M.Gold,
                )
    data = block.array()
    R = ymat(np.arctan2(-direction[2], direction[0]))
    for i in range(count):
        at = a + delta * ((i + 0.5) / count)
        city.add(f"{name}_{i:02}", data, at, rot=R)


def build():
    c = City()
    # Angle, radius, altitude, size, crown style, detail. A tower on
    # either side of the sight line preserves the dancer's silhouette.
    outposts = [
        (22.75, 18600, -405, 2710, 0, 0),
        (-19.5, 22100, -405, 2230, 1, 0),
        (-44, 14700, 1760, 1730, 2, 0),
        (-66, 18100, -2170, 3250, 0, 0),
        (-89, 22600, -2170, 2300, 1, 1),
        (-116, 26400, 1090, 2460, 0, 0),
        (-146, 16800, -960, 2440, 1, 0),
        (-167, 20800, -960, 1460, 2, 1),
        (159, 23800, 90, 2980, 0, 0),
        (131, 17300, 90, 2020, 1, 0),
        (104, 19900, -1600, 1360, 0, 1),
        (80, 19900, -1600, 3160, 0, 0),
        (58, 25600, -1600, 2180, 1, 0),
        (42, 13600, 580, 1200, 1, 1),
    ]
    centers = []
    for i, (a, r, y, scale, kind, lod) in enumerate(outposts):
        p = point(a, r, y)
        centers.append(p)
        castle = island(17 + i, lod, kind, (-0.52, 0.31, 0.57) if i % 3 == 0 else (0.4, -0.14))
        if i in (0, 3, 5, 6, 8, 11):
            compass(castle, np.array([0.0, 0.814, -0.147]), 1.17, ymat(0.24) @ xmat(1.195), 1)
            castle.ring([0, 0.767, 0], 0.812, 0.009, M.Gold, zmat(0.33) @ xmat(-0.31), 67, 5)
        c.add("Court%02d" % i, castle, p, scale, ymat(-a * rad))
    for j, (u, v) in enumerate([(0, 1), (3, 4), (6, 7), (8, 9), (10, 11), (11, 12)]):
        bridge(c, "Road%d" % j, centers[u], centers[v], 2400 if u != 0 else 2560.0, True)
    # The lower districts sit on separate small rocks over the cloud floor.
    rng = np.random.default_rng(136)
    for i in range(17):
        a = i * 360 / 17 + 5.2 + rng.uniform(-3.0, 3.0)
        scale = rng.uniform(390.0, 1160.0)
        r = rng.uniform(8000.0, 14100.0)
        y = -rng.uniform(980.0, 5020.0)
        if i in (1, 7, 12, 14):
            y = rng.uniform(1220.0, 2410.0)
            scale *= 0.57
        c.add(
            "Garden%02d" % i,
            island(144 + i, 1, 2, (0.23,), True),
            point(a, r, y),
            scale,
            ymat(-a * rad),
        )
    for i in range(29):
        a = (i + 0.37) * 360 / 29.0 + rng.uniform(-2.0, 2.0)
        r = rng.uniform(33500.0, 50700.0)
        y = rng.uniform(-4500.0, 2260.0)
        scale = rng.uniform(1280.0, 3470.0)
        c.add(
            "Far%02d" % i,
            island(96 + i, 2, int(rng.choice([1, 1, 0, 2])), (-0.24,) if i % 4 == 0 else ()),
            point(a, r, y),
            scale,
            ymat(-a * rad),
        )
    # An extremely distant skyline projects between the towers.
    for j in range(14):
        group = Stone()
        a0 = (j + 0.54) * 360 / 14 + rng.uniform(-2.0, 3.0)
        r = rng.uniform(49000.0, 61000.0)
        h = rng.uniform(-5000.0, 350.0)
        site = point(a0, r, h)
        center = rng.uniform(2380.0, 4310.0)
        mountain(group, j + 1220, center, center * 0.90, 6, 2)
        for i in range(9):
            site2 = radial(2.4 * i, center * 0.16 * np.sqrt(i) * 1.6)
            scale = rng.uniform(0.12, 0.27) * center * (1.76 if i < 2 else 1.0)
            group.place(spire(int(rng.choice([1, 0, 2, 1])), 2), site2, scale)
        c.add(f"Rampart{j:02d}", group, site, rot=ymat(-a0 * rad))
    for j in range(10):
        debris = Stone()
        for k in range(13):
            a = (j + rng.random()) * 36
            r = rng.uniform(8400, 35200)
            y = r * rng.uniform(-0.38, 0.218)
            sc = r * rng.uniform(0.0018, 0.0051)
            at = point(a, r, y)
            debris.place(
                crystal_shard(5),
                at,
                sc * np.array([2.75, 2.67, 2.2]),
                ymat(a) @ xmat(0.57),
                paint={M.Crystal: M.Rock},
            )
            if k % 3 == 1:
                debris.place(crystal_shard(5), at + [0, -sc * 2.46, 0], sc * 1.56, ymat(a))
        c.add(f"Motes{j:02d}", debris)
    return c


if __name__ == "__main__":
    city = build()
    if len(sys.argv) > 2:
        from terrace import install

        install(city)
    city.save(sys.argv[1])
