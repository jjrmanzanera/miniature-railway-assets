# Geography of the Alpine Valley: one permanent map. Units are "metres" of the model. x right, y away, z up.
import numpy as np
from scipy.spatial import cKDTree

SEED = 1857

def _hash(ix, iy, s):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return h / 4294967296.0

def perlin(x, y, s=0):
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = x - x0, y - y0
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    def g(ix, iy, dx, dy):
        a = _hash(ix, iy, s) * 2 * np.pi
        return np.cos(a) * dx + np.sin(a) * dy
    n00, n10 = g(x0, y0, fx, fy), g(x0 + 1, y0, fx - 1, fy)
    n01, n11 = g(x0, y0 + 1, fx, fy - 1), g(x0 + 1, y0 + 1, fx - 1, fy - 1)
    return (n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v

def fbm(x, y, oct=5, s=0, gain=.5):
    t, a, f = 0, 1.0, 1.0
    for i in range(oct):
        t = t + a * perlin(x * f, y * f, s + i * 17)
        a *= gain; f *= 2.03
    return t

def ridged(x, y, oct=6, s=0):
    t, a, f, w = 0, .55, 1.0, 1.0
    for i in range(oct):
        n = 1 - np.abs(perlin(x * f, y * f, s + i * 13)) * 1.9
        n = np.clip(n, 0, 1) ** 2
        t = t + a * n * w
        w = np.clip(n * 1.6, 0, 1)
        a *= .52; f *= 2.05
    return t

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

# ------------------------------------------------------------ curves
def catmull(P, closed=False, step=.25):
    P = np.array(P, float); n = len(P); out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        if closed: p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        else: p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        a = .5; d = lambda q, r: max(np.linalg.norm(q - r) ** a, 1e-4)
        t0 = 0; t1 = t0 + d(p1, p0) if np.any(p0 != p1) else t0 + d(p2, p1); t2 = t1 + d(p2, p1); t3 = t2 + (d(p3, p2) if np.any(p3 != p2) else d(p2, p1))
        if not np.any(p0 != p1): p0 = 2 * p1 - p2
        if not np.any(p3 != p2): p3 = 2 * p2 - p1
        m = max(4, int(np.linalg.norm(p2 - p1) / step))
        t = np.linspace(t1, t2, m, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    out = np.concatenate(out)
    out = np.concatenate([out, out[:1] if closed else P[-1:]])
    return out

class Line:
    """A railway line as a curve measured by distance."""
    def __init__(s, pts, closed=False):
        c = catmull(pts, closed); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        s.closed, s.len = closed, L[-1]
        n = int(s.len / .25); q = np.linspace(0, s.len, n + 1)
        s.c = np.stack([np.interp(q, L, c[:, k]) for k in range(3)], 1); s.q = q
    def at(s, d):
        if s.closed: d = d % s.len
        return np.array([np.interp(d, s.q, s.c[:, k]) if 0 <= d <= s.len else (s.c[0, k] + (s.c[1, k] - s.c[0, k]) / .25 * d if d < 0 else s.c[-1, k] + (s.c[-1, k] - s.c[-2, k]) / .25 * (d - s.len)) for k in range(3)])

Z1 = 1.35   # the lakeside loop is level
LAKESIDE = Line([(-23, -34, Z1), (-8, -34.4, Z1), (8, -34.4, Z1), (22, -33, Z1), (31, -27, Z1), (34.5, -16, Z1), (33, -5, Z1), (26, 4, Z1), (16, 9.5, Z1), (4, 11.6, Z1), (-9, 12.2, Z1), (-22, 13, Z1), (-31.5, 9.5, Z1), (-36, 0, Z1), (-36.4, -13, Z1), (-34, -26, Z1), (-30, -31.6, Z1)], True)
Z2 = 11.2
UPPER = Line([(-60, 33, Z2), (-50, 31.2, Z2), (-41, 29.6, Z2), (-30, 29.3, Z2), (-18, 29.4, Z2), (-7, 29, Z2), (3, 27.6, Z2), (12, 27.2, Z2), (21, 28.4, Z2), (29, 31.5, Z2), (38, 37, Z2), (46, 44, Z2)])
UP_IN, UP_OUT = 19.2, 88.6     # tunnel mouths, by distance
RACK = Line([(-54, 40, 12.5), (-46, 44.5, 16.2), (-39.5, 49.5, 19.6), (-33, 54.2, 22.6), (-26, 57, 24.4), (-18, 57.6, 24.6)])
RACK_IN = 9.0
HIDDEN = Line([(13, 53, 14.6), (20, 53.6, 14.6), (28, 52.6, 14.6), (36, 52.8, 14.6), (45, 55, 14.6), (54, 59, 14.6)])
HID_IN, HID_OUT = 7.2, 41.5
YARD = Line([(-44, -39.2, Z1), (-34, -39.0, Z1), (-24, -39.0, Z1), (-12, -38.8, Z1), (-3, -37.2, Z1), (6, -35.0, Z1)])   # goods branch, from day 180
DEPOT = Line([(6, -35.0, Z1), (13, -37.0, Z1), (18.5, -41.4, Z1)])

RIVER = catmull([(7, 58, 22.4), (7, 52, 21.6), (7, 49.6, 21), (7.2, 46.2, 5.6), (6, 42, 4.6), (8.4, 36, 3.5), (6.6, 29, 2.6), (8.6, 21, 1.6), (8.0, 11.6, .55), (9, 5, .12), (10, -1, 0)], step=.3)
PATHS = [   # lanes and roads: points and half width
    ([(-34, -29.0), (-20, -26.4), (-6, -27.6), (4, -29.5), (14, -29.6), (24, -26), (30, -18), (30, -7), (24, 0), (12.6, 5.4), (2, 5.6), (-5, 2)], .75),
    ([(-17.5, -26.6), (-17.4, -17.5), (-16, -9), (-16.4, 0), (-17, 9), (-19, 15), (-16, 20), (-20, 25.6)], .85),
    ([(-32, -15.8), (-24, -16.6), (-17.4, -17.2), (-9, -17.4), (-3.6, -15)], .7),
    ([(-32, 2), (-24, .4), (-16.4, -1), (-8, .4), (-3, 4)], .65),
    ([(24, 0), (28, 7), (36, 9), (39.6, 15), (36, 19.6), (33, 17)], .6),
    ([(-26, 26), (-32, 34), (-30, 42), (-36, 47), (-30, 52), (-25, 55)], .42),
    ([(4, -29.5), (3, -36), (6, -44), (0, -56)], .7),
    ([(3, -38), (-14, -45), (-30, -45)], .55), ([(5, -41), (16, -46), (30, -47)], .55),
]
PADS = [(-17.4, -17.4, 4.6)]   # flat ground: x, y, radius. The buildings add theirs
PLACES = {}

def pads_from(buildings):
    for b in buildings: PADS.append((b[0], b[1], b[2]))

_line_pts = {}
def _near(name, C, x, y):
    if name not in _line_pts: _line_pts[name] = (cKDTree(C[:, :2]), C)
    t, C = _line_pts[name]
    d, i = t.query(np.stack([x.ravel(), y.ravel()], 1), workers=2)
    return d.reshape(x.shape), C[i].reshape(x.shape + (C.shape[1],))

PEAKS = [(-12, 88, 38.5, 15.5, 1.4), (-31, 84, 27, 12, 1.25), (-52, 78, 28, 14, 1.2), (10, 92, 27, 12, 1.2), (30, 87, 32, 14.5, 1.3), (52, 80, 29, 14, 1.2), (-66, 58, 21, 14, 1.1), (66, 56, 20, 14, 1.1), (1, 78, 22, 9, 1.1), (44, 95, 28, 11, 1.2), (-42, 96, 32, 12, 1.2)]

def lake_field(x, y):
    a = np.arctan2(y + 12.6, x - 13.2)
    r = np.hypot((x - 13.2) / 16.8, (y + 12.6) / 13.2)
    return r + .07 * np.sin(3 * a + .8) + .045 * np.sin(5 * a - 1.2) + .03 * fbm(x * .2, y * .2, 2, 5)   # below 1 is water

def height(x, y):
    n1 = fbm(x * .045, y * .045, 4, 1)
    # valley floor, the terrace of the upper line, the foot of the mountains
    z = 1.35 + .55 * n1 + .030 * np.clip(y + 26, 0, 40) * ss(-2, -12, x)
    z = z + (10.6 - 1.6) * ss(13.5, 27.5, y + 2.2 * n1)
    z = z + 9.5 * ss(36, 62, y + 4 * n1) + 1.8 * fbm(x * .09, y * .09, 4, 9) * ss(12, 30, y)
    # the sides of the valley
    side = np.maximum(ss(38, 58, np.abs(x) + 3.2 * n1) * ss(-34, 16, y), 0)
    z = z + 11 * side
    # mountains
    m = np.zeros_like(x)
    wx, wy = x + 3.2 * fbm(x * .07, y * .07, 3, 31), y + 3.2 * fbm(x * .07, y * .07, 3, 57)
    for px, py, h, r, k in PEAKS:
        d = np.hypot((wx - px), (wy - py) * .92) / r
        m = np.maximum(m, h * np.clip(1 - d / 1.9, 0, 1) ** k + (h * .10) * np.exp(-(d * 3.2) ** 2))
    rg = ridged(x * .062 + 3.1, y * .062, 6, 77)
    m = m * (.66 + .50 * rg) + ss(2, 12, m) * (4.6 * (ridged(x * .15, y * .15, 4, 12) - .42) + 1.5 * (ridged(x * .42, y * .42, 3, 19) - .4))
    t = ss(50, 66, y + .10 * np.abs(x))
    z = z * (1 - t) + np.maximum(z, m + 4.5) * t
    # castle rock
    d = np.hypot(x - 33.6, (y - 16) * 1.06) + 1.3 * fbm(x * .28, y * .28, 3, 40)
    rock = 13.4 * ss(10.4, 5.6, d) + 1.1 * ridged(x * .3, y * .3, 3, 8) * ss(11, 7, d) * ss(4.8, 6.2, d)
    z = np.where(rock > z, rock + 0 * z, z); z = np.maximum(z, rock)
    # the hidden bowl, the summit shelf
    b = ss(17, 9, np.hypot((x - 30) * .74, (y - 54.5) * 1.35)); z = z * (1 - b) + 14.4 * b
    b = ss(10.5, 5.5, np.hypot((x + 23) * .72, (y - 58) * 1.45)); z = z * (1 - b) + 24.4 * b
    # gorge and river
    d, c = _near("river", RIVER, x, y)
    yy = c[..., 1]
    wide = np.interp(yy, [-1, 8, 13, 22, 30, 40, 46, 48.5, 50, 58], [2.4, 1.9, 2.1, 4.2, 4.6, 2.6, 2.7, 1.9, 1.7, 1.5])
    open_ = np.interp(yy, [-1, 8, 13, 20, 28, 38, 45, 48.5, 50, 58], [4, 4.4, 7.5, 15.5, 18.0, 12.5, 5.5, 2.0, 3, 5])
    dn = d + .9 * fbm(x * .22, y * .22, 3, 71) * ss(wide * .8, wide * 2, d)
    k = ss(0, 1, (dn - wide) / np.maximum(open_ - wide, .1))
    bed = c[..., 2] - .55 + .75 * ss(wide * .55, wide * 1.02, d)
    z = np.where(dn < open_, np.minimum(z, bed * (1 - k) + z * k), z)
    # lake
    lf = lake_field(x, y)
    z = np.where(lf < 1.28, z * ss(1.0, 1.28, lf) + (1 - ss(1.0, 1.28, lf)) * (.10 - 2.7 * ss(1.02, .45, lf) + .35 * ss(1, 1.1, lf)), z)
    for px, py, r in PADS:
        d = np.hypot(x - px, y - py)
        w = ss(r * 2.0, r * .92, d)
        z = z * (1 - w) + PADZ.get((px, py), 0) * w if (px, py) in PADZ else z
    # tracks: a level bed
    for name, L, a, e in (("lake", LAKESIDE, None, None), ("up", UPPER, UP_IN - .4, UP_OUT + .4), ("rack", RACK, RACK_IN - .4, 99), ("hid", HIDDEN, HID_IN - .4, HID_OUT + .4), ("yard", YARD, None, None), ("depot", DEPOT, None, None)):
        C = L.c if a is None else L.c[(L.q >= a) & (L.q <= e)]
        d, c = _near(name, C, x, y)
        w = ss(5.4, 1.75, d)
        if name == "up": w = w * (1 - ss(17.0, 14.6, np.abs(x - 8)))   # the viaduct stands free over the gorge
        if name == "lake": w = w * (1 - ss(3.2, 2.0, np.abs(x - 8)) * (y > 6))
        z = z * (1 - w) + (c[..., 2] - .34) * w
    # tunnel hills
    for px, py, r, h in ((-47.5, 32, 7.5, 9.5), (34.5, 36.5, 6.5, 8.0), (-49, 41, 5.6, 6.8), (11.5, 53.5, 3.6, 6.5)):
        d = np.hypot(x - px, y - py) + 1.2 * fbm(x * .3, y * .3, 2, 90)
        z = np.maximum(z, 0) + 0 if False else z
        base = {(-47.5): Z2, 34.5: Z2, -49: 16, 11.5: 14.6}[px]
        z = np.maximum(z, (base + h) * ss(r * 1.35, r * .45, d) + (z * (1 - ss(r * 1.35, r * .45, d))))
        # keep the bed in front of the mouth free
    for name, L, a, e in (("up2", UPPER, UP_IN, UP_OUT), ("rack2", RACK, RACK_IN, 99), ("hid2", HIDDEN, HID_IN, HID_OUT)):
        C = L.c[(L.q >= a) & (L.q <= e)]
        d, c = _near(name, C, x, y); w = ss(2.9, 1.9, d)
        if name == "up2": w = w * (1 - ss(17.0, 14.6, np.abs(x - 8)))
        z = z * (1 - w) + np.minimum(z, c[..., 2] - .34) * w
    return z

PADZ = {}
def settle():
    """fix the level of each pad from the bare land under it"""
    PADZ.clear()
    pts = list(PADS)
    X = np.array([p[0] for p in pts], float); Y = np.array([p[1] for p in pts], float)
    H = height(X, Y)
    for p, h in zip(pts, H): PADZ[(p[0], p[1])] = float(max(h, .95))

def ground(x, y):
    return float(height(np.array([float(x)]), np.array([float(y)]))[0])
