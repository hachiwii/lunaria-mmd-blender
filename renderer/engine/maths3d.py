"""Vectorised utilities. Y up, left side of the actor +X, camera +Z."""

import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from vmd import slerp

X, Y, Z = np.eye(3)
rad = np.pi / 180.0


def unit(a):
    l = np.linalg.norm(a, axis=-1, keepdims=True)
    return a / np.maximum(1.0e-11, l)


def dot(a, b):
    return np.sum(a * b, axis=-1)


def mv(A, x):
    return np.einsum("...ij,...j->...i", A, x)


def tr(A):
    return np.swapaxes(A, -1, -2)


def turn(axis, angle):
    q = unit(np.asarray(axis)) * np.array(angle)[..., None]
    return Rotation.from_rotvec(q.reshape(-1, 3)).as_matrix().reshape(q.shape[:-1] + (3, 3))


def rx(angle):
    return turn(X, angle)


def ry(angle):
    return turn(Y, angle)


def rz(angle):
    return turn(Z, angle)


def polar(R):
    return np.arctan2(R[..., 0, 2], R[..., 2, 2])


def smooth(a, low=0.0, high=1.0):
    t = np.clip((a - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def gs(a, s=1.2):
    return gaussian_filter1d(a, s, axis=0, mode="nearest")


def quad(a):
    return Rotation.from_matrix(a.reshape(-1, 3, 3)).as_quat().reshape(a.shape[:-2] + (4,))


def matrix(q):
    return Rotation.from_quat(q.reshape(-1, 4)).as_matrix().reshape(q.shape[:-1] + (3, 3))


def qmix(a, b, w):
    return matrix(slerp(quad(a), quad(b), np.asarray(w)))


def damp(a, w):
    return matrix(slerp(np.array([0.0, 0.0, 0.0, 1.0]), quad(a), np.asarray(w)))


def continuous(q):
    flips = np.where(dot(q[1:], q[:-1]) < 0, -1, 1)
    q[1:] *= np.cumprod(flips, axis=0)[..., None]
    return q


def softrot(a, s=0.66):
    return matrix(gs(continuous(quad(a)), s))


def aim(f, t):
    a, b = unit(f), unit(t)
    v = np.cross(a, b)
    w = 1 + dot(a, b)
    q = np.concatenate([v, w[..., None]], axis=-1)
    if np.min(w) < 1e-8:
        o = np.zeros_like(q)
        o[..., :3] = np.cross(np.where((np.abs(a[..., 0]) < 0.85)[..., None], X, Z), a)
        q = np.where((w < 1e-8)[..., None], o, q)
    return matrix(q)


def basis(v, out):
    d = unit(v)
    n = unit(np.cross(d, out))
    a = np.cross(n, d)
    return np.stack([d, a, n], axis=-1)


def cap(a, maxnorm):
    mag = np.linalg.norm(a, axis=-1, keepdims=True)
    return a * np.minimum(1.0, np.asarray(maxnorm)[..., None] / np.maximum(mag, 0.00001))


def softcap(x, m):
    # smooth only the outer 15 percent
    return np.minimum(x, 0.85 * m) + 0.15 * m * np.tanh(np.maximum(0, x - 0.85 * m) / (0.15 * m))


def mix(x, y, f):
    return x + (y - x) * np.array(f)[..., None]
