import numpy as np
from maths3d import *


def look(origin, target, bank=0.0):
    back = unit(np.array(origin) - target)
    rt = unit(np.cross(Y, back))
    up = unit(np.cross(back, rt))
    raw = rz(bank * rad) @ np.stack((rt, up, back))
    view = np.eye(4)
    view[:3, :3] = raw
    view[:3, 3] = -raw @ origin
    return view


def proj_frustum(k, aspect, n, f):
    p = np.zeros((4, 4))
    p[0, 0] = k / aspect
    p[1, 1] = k
    p[2, 2] = -(f + n) / (f - n)
    p[2, 3] = -2.0 * n * f / (f - n)
    p[3, 2] = -1.0
    return p


class Camera:
    def __init__(
        self,
        size,
        target=(0, 418, 0),
        span=938.0,
        yaw=0.0,
        elevation=0.0,
        bank=0.0,
        vf=20.0,
        side=0.0,
        lift=0.0,
    ):
        self.w, self.h = size
        self.vf = vf
        self.target = np.array(target)
        self.span = span
        self.focal = 1.0 / np.tan(0.5 * rad * vf)
        self.D = 0.5 * self.focal * span
        self.eye = self.target + self.D * mv(ry(yaw * rad) @ rx(-elevation * rad), Z)
        self.view = look(self.eye, self.target, bank)
        self.side = side
        self.lift = lift
        self.perspective = self.clip()

    def clip(self, n=12.0, f=400000.0):
        p = proj_frustum(self.focal, self.w / self.h, n, f)
        p[0, 2] = -self.side
        p[1, 2] = -self.lift
        return p

    def project(self, pts):
        z = np.array(pts) @ self.view[:3, :3].T + self.view[:3, 3]
        return z[..., :2] * [-self.focal * self.h * 0.5, self.focal * self.h * 0.5] / z[..., 2:3] + [
            (0.5 + 0.5 * self.side) * self.w,
            (0.5 - 0.5 * self.lift) * self.h,
        ]

    def crop(self, box, near=12.0, far=400000.0):
        x, y, r, h = box
        proj = self.clip(near, far)
        proj[0, :] *= self.w / r
        proj[1, :] *= self.h / h
        proj[0, 2] += 1 + (2 * x - self.w) / r
        proj[1, 2] += 1 + (2 * y - self.h) / h
        return proj @ self.view
