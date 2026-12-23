# Buildings, plants and stone work of the valley. Original designs, made from code
import math, random
from kit import *

def windows(b, x, y, z, w, h, face="front", shut=None, flowers=None, frame="trim"):
    """a window on a wall. face front looks to -y, side to +x or -x"""
    rz = {"front": 0, "back": math.pi, "right": math.pi / 2, "left": -math.pi / 2}[face]
    b.push(x, y, z, rz)
    b.box(0, -.03, 0, w + .16, .10, h + .16, frame); b.box(0, -.07, 0, w, .08, h, "glass"); b.box(0, -.115, 0, .05, .04, h, frame); b.box(0, -.115, .05, w, .04, .05, frame)
    if shut:
        for i in (-1, 1): b.box(i * (w / 2 + .08 + w * .24), -.05, 0, w * .46, .07, h + .08, shut)
    if flowers:
        b.box(0, -.18, -h / 2 - .16, w + .3, .24, .16, "wood")
        for i in range(5): b.ball((i - 2) * (w + .1) / 4.6, -.2, -h / 2 - .02, .11, flowers, 6)
    b.pop()

def gable(b, w, d, z, rise, over, thick, roofm, wallm, y=0, snow=None, over_y=None):
    """a saddle roof with its ridge along y. Returns nothing"""
    oy = over if over_y is None else over_y
    b.prism([(-w / 2, z), (w / 2, z), (0, z + rise)], y - d / 2, y + d / 2, wallm)
    k = rise / (w / 2); L = w / 2 + over; n = math.hypot(1, k); tx, tz = thick * k / n, thick / n
    for s in (-1, 1):
        p = [(0, z + rise), (s * L, z + rise - L * k), (s * L + s * tx, z + rise - L * k + tz), (0, z + rise + thick * n)]
        if s < 0: p = p[::-1]
        b.prism(p, y - d / 2 - oy, y + d / 2 + oy, roofm)
        for e in (-1, 1): b.prism([(q[0] * 1.0, q[1] - .10) for q in p], y + e * (d / 2 + oy) - .06, y + e * (d / 2 + oy) + .06, "wood")
        if snow is not None:
            t0, h = thick * n + .0, .30; g = L * .985
            q = [(0, z + rise + t0), (s * g, z + rise - g * k + t0), (s * (g + .06), z + rise - g * k + t0 + h * .45), (s * g * .93, z + rise - g * .93 * k + t0 + h), (0, z + rise + t0 + h * 1.15)]
            if s < 0: q = q[::-1]
            snow.prism(q, y - d / 2 - oy * .97, y + d / 2 + oy * .97, "snowpack", smooth=False)

def chalet(rnd, w=5.6, d=5.8, floors=2, roofm="roof", lower="plaster", upper="woodwarm", shut="shutter", flowers="flowerred", balcony=True):
    b, s = MB(), MB(); h1, h2 = 1.75, 1.7
    b.box(0, 0, -1.0, w + .3, d + .3, 2.5, "stone")                       # a deep foot, for slopes
    b.box(0, 0, .25 + h1 / 2, w, d, h1, lower); z = .25 + h1
    if floors > 1: b.box(0, 0, z + h2 / 2, w + .3, d + .3, h2, upper); b.box(0, 0, z, w + .44, d + .44, .16, "wood"); z += h2
    rise = w * .33
    gable(b, w + .3, d + .3, z, rise, .95, .16, roofm, upper, snow=s, over_y=.9)
    F = -d / 2
    b.box(-w * .02, F - .05, .25 + .62, .82, .12, 1.25, "wood"); b.box(-w * .02, F - .35, .2, 1.2, .6, .18, "stonepale"); b.box(0 - w * .02, F - .13, .25 + .75, .5, .05, .55, "glass")
    for x in (-w * .31, w * .30): windows(b, x, F, .25 + 1.0, .72, .82, shut=shut, flowers=flowers if rnd.random() < .5 else None)
    if floors > 1:
        F2 = F - .15; zz = .25 + h1 + .95
        for x in (-w * .32, 0, w * .32): windows(b, x, F2, zz, .66, .86, shut=shut if abs(x) > .1 else None, frame="trim")
        if balcony:
            b.box(0, F2 - .42, .25 + h1 + .08, w + .7, .95, .13, "wood"); b.box(0, F2 - .86, .25 + h1 + .74, w + .7, .09, .10, "wood")
            n = int(w / .34)
            for i in range(n + 1): b.box((i / n - .5) * (w + .6), F2 - .86, .25 + h1 + .42, .10, .06, .62, "woodpale" if i % 2 else "wood")
            b.box(0, F2 - .97, .25 + h1 + .70, w * .94, .2, .16, "wood")
            for i in range(int(w * 3.2)): b.ball((i / (w * 3.2 - 1) - .5) * w * .92, F2 - 1.0 - .04 * (i % 2), .25 + h1 + .84, .13, flowers if i % 4 else "flowerwhite", 6)
        windows(b, 0, F2, z + rise * .33, .62, .62)
    for sx, fc in ((w / 2, "right"), (-w / 2, "left")):
        for y in (-d * .22, d * .24):
            windows(b, sx, y, 1.3, .66, .78, fc, shut=shut)
            if floors > 1: windows(b, sx + .15 * (1 if sx > 0 else -1), y, .25 + h1 + .95, .6, .78, fc)
    cx, cy = (w * .24 * rnd.choice((-1, 1)), d * .18); cz = z + rise * .55
    b.box(cx, cy, cz + .5, .55, .55, 1.7, "stone"); b.box(cx, cy, cz + 1.38, .74, .74, .14, "stonepale"); s.box(cx, cy, cz + 1.52, .66, .66, .18, "snowpack")
    if rnd.random() < .6:   # firewood under the eaves
        for i in range(14): b.tube((w / 2 + .18, -d * .05 + .22 * (i % 5) - .5, .42 + .2 * (i // 5)), (w / 2 + .62, -d * .05 + .22 * (i % 5) - .5, .42 + .2 * (i // 5)), .1, .1, "woodpale", 7)
    return b, s, (cx, cy, cz + 1.5)

def church():
    b, s = MB(), MB(); w, d = 4.6, 8.2
    b.box(0, 0, -.8, w + .4, d + .4, 2.2, "stone"); b.box(0, 0, .3 + 1.7, w, d, 3.4, "plaster"); gable(b, w, d, 3.7, 3.2, .45, .16, "slate", "plaster", snow=s, over_y=.35)
    for sx, fc in ((w / 2, "right"), (-w / 2, "left")):
        for y in (-2.4, 0, 2.4):
            b.push(sx, y, 2.2, math.pi / 2 if sx > 0 else -math.pi / 2); b.prism([(-.36, -.9), (.36, -.9), (.36, .5), (.2, .86), (0, 1.0), (-.2, .86), (-.36, .5)], -.04, .02, "trim"); b.prism([(-.25, -.8), (.25, -.8), (.25, .45), (.14, .72), (0, .84), (-.14, .72), (-.25, .45)], -.08, 0, "glass"); b.pop()
            b.box(sx + (.2 if sx > 0 else -.2), y + 1.2, 1.4, .42, .4, 2.6, "stone")
    # the tower stands in front
    y = -d / 2 - 1.0; a = 2.7
    b.box(0, y, -.8, a + .3, a + .3, 2.2, "stone"); b.box(0, y, 4.0, a, a, 7.6, "plaster"); b.box(0, y, 5.3, a + .22, a + .22, .18, "trim"); b.box(0, y, 7.8, a + .36, a + .36, .26, "trim")
    for i in (-1, 1):
        for j in (-1, 1): b.box(i * a / 2, y + j * a / 2, 4, .34, .34, 7.5, "stonepale")
    for f, (x, yy) in {"front": (0, y - a / 2), "right": (a / 2, y), "left": (-a / 2, y)}.items():
        rz = {"front": 0, "right": math.pi / 2, "left": -math.pi / 2}[f]
        b.push(x, yy, 6.55, rz); b.tube((0, 0, 0), (0, -.09, 0), .74, .74, "gold", 24); b.tube((0, 0, 0), (0, -.12, 0), .63, .63, "trim", 24); b.box(0, -.14, .2, .07, .04, .46, "iron"); b.box(.14, -.14, 0, .34, .04, .07, "iron"); b.pop()
        b.push(x, yy, 4.2, rz); b.prism([(-.3, -.6), (.3, -.6), (.3, .4), (0, .8), (-.3, .4)], -.07, .02, "glass"); b.pop()
    b.prism([(-.55, .3), (.55, .3), (.55, 1.7), (.3, 2.1), (0, 2.25), (-.3, 2.1), (-.55, 1.7)], y - a / 2 - .08, y - a / 2 + .05, "wood")
    z = 7.9; q = a / 2 + .22   # the spire: a square foot that turns to eight sides
    ring = lambda r, zz, k=0: [(r * math.cos(i * math.pi / 4 + math.pi / 8), y + r * math.sin(i * math.pi / 4 + math.pi / 8), zz) for i in range(8)]
    P = [ring(q * 1.28, z), ring(q * .86, z + 1.0), ring(q * .60, z + 2.2), ring(.02, z + 6.6)]
    for t, m in ((b, "copper"),): t.add([v for r in P for v in r], [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(3) for i in range(8)], m)
    b.ball(0, y, z + 6.7, .2, "gold", 10); b.box(0, y, z + 7.25, .07, .07, .9, "gold"); b.box(0, y, z + 7.38, .42, .07, .07, "gold")
    return b, s

def station(big=True, name="valley"):
    b, s = MB(), MB(); w, d = (10.5, 3.6) if big else (6.6, 3.2)
    b.box(0, 0, -.6, w + .3, d + .3, 1.9, "stone"); b.box(0, 0, .35 + 1.15, w, d, 2.3, "plaster"); b.box(0, 0, 2.6, w + .15, d + .15, .16, "wood")
    b.push(rz=math.pi / 2); gable(b, d, w, 2.65, 1.45, .75, .16, "roofred", "woodwarm", snow=s if False else None, over_y=.6); b.pop()
    s.push(rz=math.pi / 2); gable(MB(), d, w, 2.65, 1.45, .75, .16, "roofred", "woodwarm", snow=s, over_y=.6); s.pop()
    n = 7 if big else 4
    for i in range(n):
        x = (i / (n - 1) - .5) * w * .86
        if big and i == 3: continue
        windows(b, x, -d / 2, 1.55, .7, 1.15, shut="shutterred" if big else "shutter")
    if big:   # the middle house with the clock
        cw = 3.0; b.box(0, -.25, 2.2, cw, d + .5, 4.4, "plaster"); b.push(0, -.25); gable(b, cw, d + .5, 4.4, 1.55, .5, .16, "roofred", "woodwarm", snow=None, over_y=.5); b.pop()
        s.push(0, -.25); gable(MB(), cw, d + .5, 4.4, 1.55, .5, .16, "roofred", "woodwarm", snow=s, over_y=.5); s.pop()
        F = -.25 - (d + .5) / 2; b.box(0, F - .05, 1.15, 1.2, .1, 1.6, "wood"); b.box(0, F - .1, 1.2, .9, .06, 1.2, "glass")
        b.push(0, F, 4.45); b.tube((0, 0, 0), (0, -.1, 0), .56, .56, "wood", 22); b.tube((0, 0, 0), (0, -.14, 0), .47, .47, "lamp", 22); b.box(0, -.16, .13, .05, .03, .3, "iron"); b.box(.1, -.16, 0, .24, .03, .05, "iron"); b.pop()
        for x in (-.75, .75): windows(b, x, F, 3.2, .6, .8, shut=None)
    # platform and its roof
    P = w + (5.5 if big else 3); py = -d / 2 - 1.15
    b.box(0, py, .0, P, 2.0, .75, "stonepale"); b.box(0, py - .93, .39, P, .16, .06, "trim")
    if big:
        for sx in (-1, 1):
            x0 = sx * (w / 2 - 1.6 + .2); b.box(x0, py - .1, 2.55, 4.6, 1.9, .12, "slate"); b.box(x0, py - 1.02, 2.5, 4.6, .08, .26, "trim"); s.box(x0, py - .1, 2.72, 4.55, 1.85, .24, "snowpack")
            for q in (-1.9, 0, 1.9): b.box(x0 + q, py - .55, 1.4, .13, .13, 2.2, "shutter"); b.box(x0 + q, py - .3, 2.3, .09, .6, .09, "shutter")
    for q in (-.36, .36): b.box(q * P * 1.05, py + .3, .62, 1.0, .3, .08, "wood"); b.box(q * P * 1.05, py + .44, .82, 1.0, .06, .3, "wood"); b.box(q * P * 1.05, py + .3, .48, .8, .2, .2, "iron")
    b.box(w / 2 + 1.6, py + .2, .7, .7, .5, .5, "woodwarm"); b.box(w / 2 + 1.6, py + .2, 1.1, .5, .42, .34, "leaf" if False else "woodpale")
    return b, s

def lamppost(b, x=0, y=0, z=0, h=2.5):
    b.tube((x, y, z), (x, y, z + h), .065, .045, "iron", 7); b.lathe([(.17, z), (.12, z + .16), (.06, z + .3)], "iron", 8, x, y); b.lathe([(.05, z + h), (.17, z + h + .1), (.2, z + h + .38), (.05, z + h + .42)], "lamp", 8, x, y); b.lathe([(.27, z + h + .38), (.02, z + h + .62)], "iron", 8, x, y)

def fountain():
    b = MB(); b.lathe([(1.55, -.4), (1.55, .5), (1.3, .5), (1.3, .3), (0, .3)], "stonepale", 18); b.lathe([(1.28, .36), (0, .38)], "foam", 18); b.lathe([(.26, .3), (.2, 1.5), (.62, 1.62), (.66, 1.78), (.12, 1.7), (.1, 2.3), (.0, 2.4)], "stonepale", 14); b.ball(0, 0, 2.5, .2, "gold", 8); return b

def fir(rnd, h=5.2, r=1.45, layers=8, m="fir"):
    """skirts of twigs, each with its own ragged rim, hanging a little"""
    b = MB(); b.tube((0, 0, -.6), (0, 0, h * .3), .16, .12, "bark", 7)
    for k in range(layers):
        t = k / (layers - 1); z0 = h * (.10 + .74 * t ** .95); R = r * (1 - t) ** .82 + .17; H = h * (.27 - .10 * t); n = 26 if t < .6 else 18; ph = rnd.random() * 9; lean = (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05)); vs, tips, fs = [], [], []
        rings = [(0, H, 0), (.34, H * .60, .12), (.70, H * .24, .42), (1.0, 0, 1.0), (.62, .03 * h, .1)]
        for q, zz, tp in rings:
            for i in range(n):
                a = 2 * math.pi * i / n + ph; j = 1 + (.17 * (1 if i % 2 else -1) + .16 * math.sin(3 * a + ph) + rnd.uniform(-.09, .09)) * (q if tp > .05 else 0)
                vs.append((lean[0] * z0 + R * q * j * math.cos(a), lean[1] * z0 + R * q * j * math.sin(a), z0 + zz - (.16 * R * (1 if i % 2 else 0) + .05 * rnd.random()) * (q ** 2) * (1 if tp > .05 else 0))); tips.append(tp * (1 if i % 2 else .45) * (.75 + .25 * rnd.random()))
        for a in range(4):
            for i in range(n): fs.append((a * n + n + i, a * n + n + (i + 1) % n, a * n + (i + 1) % n, a * n + i))
        b.add(vs, fs, m, True, tip=tips)
    return b

def tree(rnd, h=4.2, r=1.7, m="leaf"):
    b = MB(); b.tube((0, 0, -.5), (0, 0, h * .55), .17, .10, "bark", 8)
    for i in range(3): a = i * 2.1; b.tube((0, 0, h * .36), (r * .5 * math.cos(a), r * .5 * math.sin(a), h * .62), .08, .05, "bark", 6)
    for i in range(9): a = i * 2.4 + rnd.random(); q = r * (.62 if i < 6 else .25) * rnd.uniform(.8, 1.05); b.ball(q * math.cos(a), q * math.sin(a), h * (.58 if i < 6 else .84) + rnd.uniform(-.2, .25), r * rnd.uniform(.46, .60), m, 12, .86, rnd=.16, seed=rnd.randrange(999))
    return b

def bare(rnd, h=4.2, r=1.6):
    """a tree in winter: fine branches that hold the frost"""
    b = MB()
    def grow(p, d, L, w, k):
        q = p + d * L; b.tube(tuple(p), tuple(q), w, w * .68, "bark" if k > 3 else "twig", 6 if k > 2 else 4, False)
        if k == 0: return
        for i in range(3 if k > 1 else 3):
            e = (d + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), rnd.uniform(-.12, .55)))).normalized(); grow(q, e, L * rnd.uniform(.62, .82), w * .62, k - 1)
    grow(Vector((0, 0, -.3)), Vector((0, 0, 1)), h * .36, .17, 5); return b

def bush(rnd, m="bush"):
    b = MB()
    for i in range(5): b.ball(rnd.uniform(-.35, .35), rnd.uniform(-.3, .3), .2 + rnd.uniform(0, .16), rnd.uniform(.28, .42), m, 9, .8, rnd=.2, seed=rnd.randrange(999))
    return b

def boulder(rnd):
    b = MB(); b.ball(0, 0, .15, .8, "rock", 9, rnd.uniform(.55, .85), rnd.uniform(.8, 1.2), rnd.uniform(.7, 1), rnd=.42, seed=rnd.randrange(999))
    for i in range(len(b.sm)): b.sm[i] = False
    return b

def flowers(rnd, m):
    b = MB()
    for i in range(12): x, y = rnd.gauss(0, .34), rnd.gauss(0, .3); z = rnd.uniform(.12, .26); b.tube((x, y, -.05), (x, y, z), .015, .012, "bush", 4, False); b.ball(x, y, z, rnd.uniform(.05, .085), m, 6, .7)
    return b

def tuft(rnd):
    b = MB()
    for i in range(9): a = rnd.random() * 6.28; q = rnd.uniform(.06, .2); h = rnd.uniform(.2, .42); b.add([(q * math.cos(a) - .03, q * math.sin(a), -.03), (q * math.cos(a) + .03, q * math.sin(a), -.03), (q * 2.1 * math.cos(a), q * 2.1 * math.sin(a), h)], [(0, 1, 2)], "bush")
    return b

def castle(ruin=False):
    b, s = MB(), MB(); st = "stonepale"
    R = [(-4.6, -3.6), (4.6, -3.8), (5.0, 3.4), (-4.4, 3.8)]; H = [5.2, 4.8, 5.6, 5.0]
    if ruin: H = [3.0, 1.6, 3.6, 2.2]
    for i in range(4):   # walls
        (x0, y0), (x1, y1) = R[i], R[(i + 1) % 4]; L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); h = 3.2 if not ruin else [1.6, 1.0, 1.8, 1.3][i]
        b.push((x0 + x1) / 2, (y0 + y1) / 2, 0, a); b.box(0, 0, h / 2 - 1.5, L, .7, h + 3, st); n = int(L / .85)
        for k in range(n):
            if ruin and (k * 7 + i) % 5 < 3: continue
            b.box((k + .5) / n * L - L / 2, -.24, h + .24, .46, .24, .5, st); s.box((k + .5) / n * L - L / 2, -.24, h + .54, .44, .24, .10, "snowpack")
        if not ruin: s.box(0, .1, h + .06, L, .42, .14, "snowpack")
        b.pop()
    for i, (x, y) in enumerate(R):   # round towers
        r, h = 1.35, H[i]
        if ruin:   # an open, broken ring
            b.lathe([(r * 1.14, -2.5), (r * 1.08, .3), (r, .8), (r, h - .9), (r * .74, h - .9), (r * .74, h - 2.2), (0, h - 2.2)], st, 18, x, y); R3 = random.Random(i + 3); top = [max(.12, (.55 + .5 * math.sin(k * .35 + i * 2)) * 1.7 + R3.uniform(-.25, .25)) for k in range(18)]
            for k in range(18): b.push(x, y, h - .95, k * math.pi / 9); s.push(x, y, h - .95, k * math.pi / 9); b.box(r * .87, 0, 0, r * .27, r * .37, top[k], st, True); s.box(r * .87, 0, top[k], r * .24, r * .34, .10, "snowpack", True); b.pop(); s.pop()
            continue
        b.lathe([(r * 1.14, -2.5), (r * 1.08, .3), (r, .8), (r, h), (r * 1.2, h + .3), (r * 1.2, h + .75)], st, 18, x, y); b.lathe([(r * 1.2, h + .75), (0, h + .76)], st, 18, x, y)
        if not ruin:
            b.lathe([(r * 1.42, h + .62), (r * 1.05, h + 1.35), (r * .5, h + 2.7), (.03, h + 4.0)], "slate", 18, x, y); b.tube((x, y, h + 3.9), (x, y, h + 5.0), .035, .03, "gold", 6); b.box(x + .42, y, h + 4.72, .8, .04, .42, "cloth")
            for a in (-1.9, -1.2, -.4): b.push(x, y, h * .62, a + math.pi / 2); b.prism([(-.14, -.4), (.14, -.4), (.14, .25), (0, .45), (-.14, .25)], -r - .05, -r + .1, "glass"); b.pop()
    if ruin:
        b.box(.3, .8, 1.0, 3.4, 3.0, 5, st); b.box(-.9, .8, 4.0, 1.0, 2.6, 1.8, st); b.box(1.5, 1.7, 3.8, 1.0, .9, 1.2, st); b.box(.4, -.72, 2.1, .7, .1, 1.2, "dark")
        for i in range(12): R2 = random.Random(i); b.box(R2.uniform(-4, 4), R2.uniform(-5, -4.4), R2.uniform(-.1, .1), .7, .6, .5, st)
        return b, s
    # keep, hall, gate
    b.box(.9, 1.1, 2.9, 4.2, 3.6, 8.8, st); z = 7.3
    for i in range(6): b.box(.9 + (i - 2.5) * .8, -.72, z + .2, .44, .24, .5, st)
    b.push(.9, 1.1); gable(b, 3.7, 3.2, z, 3.0, .28, .15, "slate", st, snow=s, over_y=.22); b.pop(); s.M = [Matrix()] ; s.v = s.v
    for x in (-.4, .9, 2.2):
        for zz in (2.8, 5.0): windows(b, x, -.70, zz, .46, .95, frame=st)
    for zz in (3.2, 5.4): windows(b, 3.0, 1.0, zz, .46, .95, "right", frame=st)
    b.lathe([(1.0, -1), (1.0, 9.2), (1.22, 9.5), (1.22, 9.95), (0, 9.96)], st, 16, -2.0, 1.9); b.lathe([(1.45, 9.8), (1.0, 10.7), (.45, 12.2), (.03, 13.6)], "slate", 16, -2.0, 1.9); b.tube((-2, 1.9, 13.5), (-2, 1.9, 14.7), .04, .03, "gold", 6); b.box(-1.5, 1.9, 14.4, .95, .04, .5, "cloth")
    for a in (-1.5, -.6): b.push(-2, 1.9, 7.6, a + math.pi / 2); b.prism([(-.17, -.45), (.17, -.45), (.17, .3), (0, .5), (-.17, .3)], -1.06, -.9, "glass"); b.pop()
    b.box(-1.0, -3.7, 1.7, 2.3, 1.5, 6.4, st); b.push(-1.0, -3.7); gable(b, 2.3, 1.5, 4.9, 1.5, .25, .13, "slate", st, over_y=.2); b.pop(); b.prism([(-1.65, -.6), (-.35, -.6), (-.35, 1.3), (-.6, 1.75), (-1.0, 1.95), (-1.4, 1.75), (-1.65, 1.3)], -4.52, -4.4, "wood"); windows(b, -1.0, -4.45, 3.3, .5, .8, frame=st)
    for x in (-2.3, .3): b.box(x, -4.55, 2.7, .55, .05, 1.9, "cloth"); b.box(x, -4.58, 2.8, .2, .03, .6, "gold")
    return b, s

def viaduct(line, a, e, foot, spans):
    """arches along the line from a to e. foot(x, y) is the land under a pier"""
    b = MB(); W = 2.7; top = -.36; cut = [a + (e - a) * i / spans for i in range(spans + 1)]
    for i in range(spans):
        p, q = line.at(cut[i]), line.at(cut[i + 1]); L = math.hypot(*(q - p)[:2]); ang = math.atan2(q[1] - p[1], q[0] - p[0]); m = (p + q) / 2
        b.push(m[0], m[1], p[2], ang); r = L / 2 - .62; ztop = -1.05; poly = [(-L / 2 - .03, top), (-L / 2 - .03, ztop - r * 1.0)]; poly += [(-r * math.cos(t * math.pi / 14), ztop - r + r * math.sin(t * math.pi / 14)) for t in range(15)]; poly += [(L / 2 + .03, ztop - r * 1.0), (L / 2 + .03, top)]
        # the wall over the arch, in quads so that it stays a clean solid
        for t in range(14):
            x0, z0 = -r * math.cos(t * math.pi / 14), ztop - r + r * math.sin(t * math.pi / 14); x1, z1 = -r * math.cos((t + 1) * math.pi / 14), ztop - r + r * math.sin((t + 1) * math.pi / 14); b.prism([(x0, z0), (x1, z1), (x1, top), (x0, top)], -W / 2, W / 2, "stonepale")
            nx0, nz0, nx1, nz1 = x0 * 1.0, z0, x1, z1; k = 1.13
            b.prism([(x0, z0), (x1, z1), (x1 * k, ztop - r + (z1 - ztop + r) * k), (x0 * k, ztop - r + (z0 - ztop + r) * k)], -W / 2 - .09, -W / 2 + .02, "stone")
        for sx in (-1, 1): b.box(sx * (L / 2 - .3), 0, (top + ztop - r) / 2, .64, W, top - ztop + r, "stonepale")
        b.box(0, 0, top + .10, L + .1, W + .42, .24, "stone")
        for sy in (-1, 1): b.box(0, sy * (W / 2 + .1), top + .48, L + .1, .2, .56, "stonepale"); b.box(0, sy * (W / 2 + .1), top + .79, L + .1, .32, .11, "stone")
        b.pop()
    for i in range(spans + 1):
        p = line.at(cut[i]); L = (e - a) / spans; q0 = line.at(cut[i] - .5); q1 = line.at(cut[i] + .5); ang = math.atan2(q1[1] - q0[1], q1[0] - q0[0]); r = L / 2 - .62; zt = p[2] - 1.05 - r; zb = foot(p[0], p[1]) - 1.2
        if zt - zb < .3: zb = zt - .3
        b.push(p[0], p[1], 0, ang); h = zt - zb; k = 1 + .045 * h; X, Y = .66, W / 2
        b.add([(sx * X * m, sy * Y * m, zz) for zz, m in ((zb, k), (zt, 1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "stonepale"); b.box(0, 0, zt, X * 2.35, W + .34, .26, "stone"); b.pop()
    return b

def portal():
    """a tunnel mouth. The line runs along x, the open side looks to -x"""
    b = MB(); r = 1.75; H = 2.55; n = 12; out = 2.75; top = 5.4
    arc = lambda q: [(-q * math.cos(i * math.pi / n), H + q * math.sin(i * math.pi / n)) for i in range(n + 1)]
    A = arc(r)
    for i in range(n): (y0, z0), (y1, z1) = A[i], A[i + 1]; b.prism([(y0, z0), (y1, z1), (y1, top), (y0, top)], -.1, .8, "stonepale", "x")
    for s in (-1, 1): b.box(.35, s * (r + (out - r) / 2), (top - 2) / 2, .9, out - r, top + 2, "stonepale")
    B = arc(r + .42)
    for i in range(n): b.prism([A[i], A[i + 1], B[i + 1], B[i]], -.26, 0, "stone" if i % 2 else "trim", "x")
    for s in (-1, 1): b.box(-.1, s * (r + .2), H / 2 - .5, .3, .42, H + 1, "stone"); b.box(.4, s * (out + .8), 1.0, .7, 1.8, 5.4 - 1.2, "stone"); b.box(.4, s * (out + 2.3), .2, .7, 1.6, 3.4, "stone")
    b.box(.35, 0, top + .14, 1.2, out * 2 + .4, .32, "stone"); b.box(-.2, 0, top - .55, .16, .7, .6, "stone")
    b.prism([(-r - .1, -1)] + [(y * 1.05, z) for y, z in A] + [(r + .1, -1)], .72, .78, "dark", "x")
    b.box(-.16, r + .75, 3.0, .14, .14, .3, "lamp")
    return b

def depot():
    b, s = MB(), MB(); n = 4
    for i in range(n):
        b.push(0, 0, 0, math.radians(-33 + 22 * i)); w = 3.5; x0, x1 = 6.6, 13.2; b.box((x0 + x1) / 2, 0, 1.4, x1 - x0, w + .5, 3.8, "stone"); b.push((x0 + x1) / 2, 0, 0, math.pi / 2); gable(b, w + .5, x1 - x0, 3.3, 1.35, .3, .16, "slate", "woodwarm", over_y=.35); b.pop()
        b.pop(); s.push(0, 0, 0, math.radians(-33 + 22 * i)); s.push((x0 + x1) / 2, 0, 0, math.pi / 2); gable(MB(), w + .5, x1 - x0, 3.3, 1.35, .3, .16, "slate", "woodwarm", snow=s, over_y=.35); s.pop(); s.pop(); b.push(0, 0, 0, math.radians(-33 + 22 * i))
        b.box(x0 - .02, 0, 1.45, .12, 2.7, 2.9, "wood"); b.box(x0 - .07, 0, 1.45, .10, 2.3, 2.6, "dark" if i % 2 else "woodwarm"); b.box(x0 - .1, 0, 3.7, .1, 1.4, .5, "glass"); b.box((x0 + x1) / 2 + 1, .6, 5.0, .7, .7, 1.2, "stone"); b.box(x0 - .16, 1.7, 2.9, .2, .2, .3, "lamp")
        for y in (-.72, .72): b.box(4.6, y, .0, 4.0, .09, .12, "steel")
        b.pop()
    b.lathe([(3.5, -.6), (3.5, .06), (3.1, .06), (3.1, -.35), (0, -.35)], "stonepale", 28); b.push(0, 0, 0, math.radians(35)); b.box(0, 0, -.05, 6.2, 2.0, .22, "wood")
    for y in (-.72, .72): b.box(0, y, .10, 6.2, .09, .1, "steel")
    b.box(1.6, 1.25, .5, .9, .7, 1.2, "woodwarm"); b.pop()
    return b, s

def watertower():
    b = MB()
    for i in range(4): a = i * math.pi / 2 + .78; b.tube((1.0 * math.cos(a), 1.0 * math.sin(a), -.5), (.75 * math.cos(a), .75 * math.sin(a), 3.2), .12, .1, "wood", 6)
    b.lathe([(0, 3.1), (1.15, 3.1), (1.2, 5.0), (0, 5.02)], "woodwarm", 18); b.lathe([(1.22, 3.5), (1.24, 3.62)], "iron", 18); b.lathe([(1.22, 4.5), (1.24, 4.62)], "iron", 18); b.lathe([(1.45, 4.95), (.04, 6.1)], "slate", 18); return b

def boat(kind="row"):
    b = MB(); L, W = (2.6, 1.0) if kind == "row" else (3.4, 1.2)
    n = 9; v = []
    for zz, k in ((-.12, .55), (.42, 1.0)):
        for i in range(n): t = i / (n - 1) * 2 - 1; q = W / 2 * (1 - abs(t) ** 2.6) * k + .02; v += [(t * L / 2 * (.9 if zz < 0 else 1), -q, zz + .16 * t * t), (t * L / 2 * (.9 if zz < 0 else 1), q, zz + .16 * t * t)]
    f = [(i * 2, i * 2 + 2, i * 2 + n * 2 + 2, i * 2 + n * 2) for i in range(n - 1)] + [(i * 2 + 1, i * 2 + 1 + n * 2, i * 2 + n * 2 + 3, i * 2 + 3) for i in range(n - 1)] + [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n - 1)]
    b.add(v, f, "woodwarm" if kind == "row" else "trim", True)
    for x in (-.6, .3): b.box(x, 0, .30, .26, W * .82, .06, "woodpale")
    if kind == "sail":
        b.tube((.2, 0, .1), (.2, 0, 4.2), .05, .035, "woodpale", 6); b.add([(.12, 0, .75), (-1.5, .22, .8), (.12, 0, 4.0), (.28, 0, .8), (1.55, -.2, .7), (.26, 0, 3.6)], [(0, 1, 2), (2, 1, 0), (3, 4, 5), (5, 4, 3)], "cloth2"); b.box(-.7, .1, .72, 1.7, .05, .05, "woodpale")
    return b

def person(rnd, coat=None, hat=True):
    b = MB(); c = coat or rnd.choice(["cloth", "clothgreen", "cloth2", "flowerblue", "wood"]); b.tube((0, 0, 0), (0, 0, .42), .12, .15, "wood", 7); b.tube((0, 0, .36), (0, 0, .92), .21, .13, c, 8); b.ball(0, 0, 1.07, .16, "skin", 8)
    if hat: b.lathe([(.23, 1.13), (.14, 1.17), (.11, 1.30), (0, 1.31)], "wood", 8)
    return b
