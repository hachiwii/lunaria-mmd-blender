"""Vector templates for the pearl, enamel and gold inlay of the clock."""

import numpy as np
from math import sin, cos, pi
import cairocffi as cr
from pathlib import Path

tau = 2.0 * pi


def craft(filename, pixels=4096):
    surface = cr.ImageSurface(cr.FORMAT_A8, pixels, pixels)
    ctx = cr.Context(surface)
    ctx.translate(pixels * 0.5, pixels * 0.5)
    ctx.scale(pixels / 4096.0, pixels / 4096.0)
    ctx.set_line_cap(cr.LINE_CAP_ROUND)
    ctx.set_line_join(cr.LINE_JOIN_ROUND)

    def shade(v=1.0):
        ctx.set_source_rgba(1.0, 1.0, 1.0, v)

    def stroke(w):
        if w == 0:
            ctx.fill()
        else:
            ctx.set_line_width(w)
            ctx.stroke()

    def circle(r, w=0, x=0, y=0):
        ctx.new_path()
        ctx.arc(x, y, r, 0, tau)
        stroke(w)

    def ray(x0, x1, w=3.0, y=0.0):
        ctx.move_to(x0, y)
        ctx.line_to(x1, y)
        stroke(w)

    def kite(x, r, d, w=0):
        ctx.move_to(x - r, 0)
        ctx.line_to(x, d)
        ctx.line_to(x + r, 0)
        ctx.line_to(x, -d)
        ctx.close_path()
        stroke(w)

    def petal(x, end, d, w, s=0.0):
        l = end - x
        ctx.move_to(x, 0.0)
        ctx.curve_to(x + 0.53 * l, d + s, x + 0.59 * l, d + s, end, 0.0)
        ctx.curve_to(x + 0.53 * l, -d + s, x + 0.59 * l, -d + s, x, 0.0)
        ctx.close_path()
        stroke(w)

    def sectors(n, phase=0.0):
        ctx.save()
        ctx.rotate(phase)
        for k in range(n):
            ctx.save()
            yield k
            ctx.restore()
            ctx.rotate(tau / n)
        ctx.restore()

    channels = []

    def finish():
        surface.flush()
        channels.append(np.frombuffer(surface.get_data(), "u1").reshape(pixels, pixels).copy())
        ctx.set_operator(cr.OPERATOR_CLEAR)
        ctx.paint()
        ctx.set_operator(cr.OPERATOR_OVER)
        shade()

    shade()
    for r, w in [
        (47, 3),
        (123, 3),
        (182, 7),
        (192, 2),
        (381, 2.7),
        (594, 5),
        (612, 3),
        (631, 5),
        (885, 3),
        (929, 8),
        (954, 3),
        (1043, 2),
        (1093, 11),
        (1118, 4),
        (1194, 4),
        (1241, 11),
        (1308, 3),
        (1541, 2),
        (1604, 7),
        (1620, 3),
        (1720, 8),
        (1752, 3),
        (1886, 5),
        (1916, 9),
        (1931, 3),
    ]:
        circle(r, w)
    for i in sectors(12):
        petal(56, 588, 119.0, 3.4, 26.0)
        petal(169, 582, 98.0, 3.7, 27.0)
        ray(96, 154, 4)
        ray(219, 541, 2.7)
        kite(595, 23, 13, 4.0)
        kite(1097, 85, 24.0, 6.0)
        kite(955, 54, 23, 3.0)
        petal(428, 929, 127.0, 4.6, -18.0)
        circle(22, 3.0, 717)
        ray(638, 681, 2.0)
        ray(750, 821, 2.0)
        for j in (-1, 1):
            ctx.save()
            ctx.scale(1.0, j)
            ctx.move_to(605.0, 0.0)
            ctx.curve_to(797.0, 10.0, 786.0, 214.0, 873.0, 145.0)
            ctx.curve_to(908.0, 121.0, 839.0, 97.0, 847.0, 133.0)
            stroke(3.6)
            ctx.restore()
        ctx.rotate(pi / 12)
        petal(323, 822, 69, 3.9)
        kite(845, 65, 18)
        circle(12, 2.7, 1009.0)
    for i in sectors(24):
        ray(1091, 1229, 3)
        kite(1480, 229, 107, 5.4)
        kite(1480, 168, 76, 2.9)
        petal(1309, 1594, 53, 3.0)
        for j in (-1, 1):
            ctx.save()
            ctx.scale(1, j)
            ctx.move_to(1263, 0)
            ctx.curve_to(1480, 28, 1413, 249, 1593, 146)
            ctx.curve_to(1616, 118, 1565, 108, 1566, 132)
            ctx.curve_to(1566, 149, 1590, 148, 1590, 132)
            stroke(4.0)
            ctx.restore()
        ctx.rotate(pi / 24)
        ray(1254, 1409, 3)
        kite(1452, 47, 20, 3.0)
        circle(12, 3.7, 1527.0)
    for i in sectors(144):
        ray(1621, 1679 if i % 3 else 1705, 2.9 if i % 3 else 8.0)
        if i % 2 == 0:
            kite(1816, 62, 52, 4.0)
        else:
            kite(1816, 34, 25)
    finish()
    for i in sectors(6):
        petal(47, 441, 38, 3.6)
        ray(411, 1029, 2.0)
        kite(955, 99.0, 15)
        ctx.rotate(pi / 6)
        petal(184, 494, 43, 3.6)
    for i in sectors(24):
        kite(1188, 57, 18.0, 2.3)
        ctx.rotate(pi / 24)
        petal(608, 1127, 54.0, 4.0)
        ray(897, 1050, 2)
        circle(14.0, 0, 1242)
        ray(1268, 1360, 3)
    for i in sectors(96):
        ray(954, 980 if i % 4 else 1011, 2.9)
        ctx.rotate(pi / 96)
        ray(1156 if i % 3 else 1137, 1194, 2.7)
        if i % 2 == 0:
            ray(1753, 1896, 4)
            kite(1815, 36, 16, 3)
    for r in (83, 233, 373, 622, 889, 961, 1038, 1136, 1295, 1664, 1872):
        circle(r, 2.25)
    finish()
    circle(52.0, 4.0)
    circle(195.0, 4.0)
    circle(617.0, 6.0)
    circle(934.0, 3.0)
    circle(1112.0, 5.0)
    circle(1308.0, 3.0)
    circle(1726.0, 7.0)
    circle(1910.0, 10.0)
    for i in sectors(12):
        kite(592, 21.0, 12.0)
        circle(15, 0, 717)
        kite(949, 49.0, 17.0)
        kite(1093, 51, 17.0)
        ctx.rotate(pi / 12)
        circle(12, 0, 943.0)
        kite(1500, 71, 12.0)
    for i in sectors(72):
        circle(5.0, 0, 388)
        circle(7.0, 0, 884.0)
        circle(8.0, 0, 1046.0)
        kite(1816, 49, 38, 4.0)
    finish()
    # Inlaid enamel and mirror shapes.
    for i in sectors(12):
        shade(0.38)
        petal(147, 577, 91.0, 0.0, 27.0)
        shade(0.23)
        petal(473, 901, 116.0, 0.0, -18.0)
        shade(0.48)
        kite(957, 54, 19)
        kite(1096, 83, 23.0)
        ctx.rotate(pi / 12.0)
        shade(0.32)
        petal(387, 812, 66.0, 0)
    for i in sectors(24):
        shade(0.35)
        kite(1480, 224, 105)
        shade(0.67)
        petal(1321, 1579, 52, 0)
        ctx.rotate(pi / 24)
        shade(0.16)
        petal(640, 1127, 57.0, 0)
    for r, w, alpha in [
        (179, 16, 0.23),
        (612, 29, 0.3),
        (1114, 31, 0.28),
        (1194, 79, 0.20),
        (1278, 47, 0.25),
        (1726, 50, 0.41),
        (1816, 120, 0.27),
        (1911, 30, 0.68),
    ]:
        shade(alpha)
        circle(r, w)
    finish()
    path = Path(filename)
    path.parent.mkdir(exist_ok=True, parents=True)
    np.stack(channels, -1).tofile(path)


if __name__ == "__main__":
    import sys

    craft(sys.argv[1])
