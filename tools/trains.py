# The rolling stock. All designs are original. Each vehicle stands on z = 0 (top of the rail) and runs towards +x
import math, random
from kit import *
import build as B

def paint(name, col, rough=.32, metal=.0, coat=.5): return mat("p_" + name, col, rough, metal, coat=coat, snow=.10)
def paints():
    for n, c, *r in (("black", (.020, .022, .026)), ("burgundy", (.27, .018, .030)), ("red", (.56, .035, .030)), ("cream", (.80, .70, .50)), ("green", (.030, .165, .085)), ("deepgreen", (.020, .095, .060)), ("navy", (.018, .040, .135)), ("blue", (.045, .15, .34)), ("orange", (.72, .25, .035)), ("yellow", (.80, .47, .045)), ("silver", (.60, .62, .64), .22, .85), ("grey", (.24, .255, .27)), ("teal", (.030, .24, .25)), ("copper", (.62, .26, .12), .25, 1.0), ("goldp", (.83, .55, .17), .22, 1.0), ("white", (.82, .82, .79)), ("plum", (.16, .035, .10)), ("brown", (.19, .085, .040))): paint(n, *([c] + list(r)))
    mat("wood2", (.40, .21, .09), .55, bump=.2, scale=5, kind="planks", snow=.1); mat("headlamp", (1, .95, .8), .3, emit=(1.0, .78, .45, 34.0, 1)); mat("cabin", (.05, .06, .07), .12, spec=.8, emit=(1.0, .60, .27, 2.6, 1)); mat("pane", (.05, .065, .08), .10, spec=.9, emit=(1.0, .60, .28, .75, 1)); mat("coal", (.015, .015, .017), .7, bump=1, scale=9); mat("tail", (.4, .02, .02), .3, emit=(1, .05, .03, 14.0, 1))

def wheels(b, xs, r=.42, m="iron", rim="steel"):
    for x in xs:
        for s in (-1, 1): b.tube((x, s * .74, r), (x, s * .92, r), r, r, m, 16); b.tube((x, s * .92, r), (x, s * .94, r), r * .80, r * .80, rim, 14); b.tube((x, s * .94, r), (x, s * .99, r), r * .22, r * .2, m, 8)
        b.tube((x, -.74, r), (x, .74, r), .08, .08, "iron", 6)
def bogie(b, x, r=.36):
    wheels(b, (x - .62, x + .62), r); [b.box(x, s * 1.0, r + .06, 1.9, .10, .22, "iron") for s in (-1, 1)]
def buffers(b, L):
    for e in (-1, 1): b.box(e * (L / 2 + .02), 0, .78, .12, 2.0, .28, "p_red"); [b.tube((e * L / 2, s * .66, .8), (e * (L / 2 + .30), s * .66, .8), .07, .16, "iron", 9) for s in (-1, 1)]
def lamps(b, x, z=.98, y=.66, top=None):
    for s in (-1, 1): b.tube((x, s * y, z), (x + .16, s * y, z), .15, .17, "brass", 12); b.tube((x + .16, s * y, z), (x + .19, s * y, z), .145, .145, "headlamp", 12)
    if top: b.tube((x + top[0], 0, top[1]), (x + top[0] + .18, 0, top[1]), .17, .19, "brass", 12); b.tube((x + top[0] + .18, 0, top[1]), (x + top[0] + .21, 0, top[1]), .165, .165, "headlamp", 12)
def barrel(b, x0, x1, r, z, m, n=22): b.tube((x0, 0, z), (x1, 0, z), r, r, m, n)
def roof(b, L, W, z, h, m, over=.10, n=10):
    P = [(-W / 2 - over, z)] + [(-(W / 2 + over) * math.cos(i * math.pi / n), z + h * math.sin(i * math.pi / n) ** .8) for i in range(1, n)] + [(W / 2 + over, z)]; b.prism(P, -L / 2, L / 2, m, "x", False)

def steam(body="p_black", trim="brass", L=7.0, r=.86, cab="p_black", band="brass", drivers=3, wheel="p_burgundy", dome="brass", chimney="iron", stream=False, tender=None, old=False):
    b = MB(); zb = 2.02; f = L / 2; b.box(-.1, 0, .92, L - .5, 1.9, .26, "iron"); b.box(-.1, 0, 1.06, L - .6, 2.16, .10, "p_burgundy" if wheel == "p_burgundy" else "iron")
    x1, x0 = f - .55, -f + 1.95; barrel(b, x0, x1, r, zb, body); b.tube((x1, 0, zb), (x1 + .10, 0, zb), r * 1.04, r * 1.0, "iron", 22); b.tube((x1 + .10, 0, zb), (x1 + .24, 0, zb), r * .72, r * .40, "iron", 18); b.tube((x1 + .24, 0, zb), (x1 + .28, 0, zb), .13, .10, trim, 10)
    for i in range(5): q = x0 + .2 + (x1 - x0 - .3) * i / 4; barrel(b, q - .045, q + .045, r * 1.025, zb, band)
    b.lathe([(.30, zb + r - .12), (.24, zb + r + .10), (.22, zb + r + .72), (.36, zb + r + .92), (.36, zb + r + 1.00), (.22, zb + r + 1.0)] if not old else [(.26, zb + r - .1), (.20, zb + r + .2), (.24, zb + r + .75), (.58, zb + r + 1.15), (.44, zb + r + 1.42), (.24, zb + r + 1.42)], chimney, 16, x1 - .42, 0); b.lathe([(.37, zb + r + .90), (.39, zb + r + .98)], trim, 16, x1 - .42, 0) if not old else None
    for x, k in ((x1 - 1.55, 1.0), (x1 - 2.65, .82)): b.lathe([(.36 * k, zb + r - .15), (.36 * k, zb + r + .20 * k), (.27 * k, zb + r + .42 * k), (0, zb + r + .52 * k)], dome, 16, x, 0)
    b.tube((x0 + .4, .3, zb + r + .1), (x0 + .4, .3, zb + r + .45), .05, .06, trim, 7)
    cx = -f + 1.05; b.box(cx, 0, 1.75, 1.75, 2.12, 1.35, cab); b.box(cx, 0, 2.74, 1.75, 2.04, .68, "cabin"); [b.box(cx + e * .82, s * .99, 2.74, .14, .10, .72, cab) for e in (-1, 1) for s in (-1, 1)]; [b.box(cx, s * 1.0, 2.74, .10, .10, .72, cab) for s in (-1, 1)]; b.push(cx, 0, 0); roof(b, 2.25, 2.12, 3.06, .42, cab if cab != "p_black" else "iron", .14); b.pop(); [b.box(cx, s * 1.075, 1.75, 1.45, .02, 1.0, band) for s in (-1, 1)]; [b.box(cx, s * 1.09, 1.75, 1.33, .02, .88, cab) for s in (-1, 1)]
    R = .60 if drivers < 4 else .52; sp = 1.36 if drivers < 4 else 1.12; xs = [x1 - 1.55 - i * sp for i in range(drivers)]; wheels(b, xs, R, wheel); wheels(b, (x1 - .30,), .36, wheel)
    for s in (-1, 1): b.box((xs[0] + xs[-1]) / 2, s * 1.04, R - .06, abs(xs[0] - xs[-1]) + .3, .07, .13, "steel"); b.tube((x1 - .75, s * 1.0, .82), (x1 + .05, s * 1.0, .82), .29, .29, body, 14); b.tube((x1 + .05, s * 1.0, .82), (x1 + .10, s * 1.0, .82), .25, .25, trim, 12); b.tube((x1 - .75, s * 1.04, .82), (xs[0] - .3, s * 1.04, R), .05, .05, "steel", 6)
    buffers(b, L - .5); b.prism([(f - .35, .75), (f + .18, .16), (f - .35, .16)], -.85, .85, "p_red" if wheel != "iron" else "iron"); lamps(b, f - .22, 1.18, .68, (-.10, zb + r * .98))
    return b

def tender(m="p_black", band="brass", wheel="p_burgundy", fill="coal", L=4.0):
    b = MB(); b.box(0, 0, .88, L, 1.95, .22, "iron"); b.box(0, 0, 1.62, L - .15, 2.1, 1.25, m); [b.box(0, s * 1.06, 1.62, L - .5, .02, .92, band) for s in (-1, 1)]; [b.box(0, s * 1.075, 1.62, L - .62, .02, .80, m) for s in (-1, 1)]; b.box(0, 0, 2.24, L - .5, 1.8, .06, "iron"); R = random.Random(2)
    for i in range(34 if fill == "coal" else 0): b.ball(R.uniform(-L / 2 + .5, L / 2 - .5), R.uniform(-.65, .65), 2.25 + R.uniform(0, .28), .24, "coal", 6, rnd=.4, seed=i)
    if fill == "wood": [b.tube((-L / 2 + .45, -.62 + .25 * (i % 6), 2.34 + .2 * (i // 6)), (L / 2 - .45, -.62 + .25 * (i % 6), 2.34 + .2 * (i // 6)), .12, .12, "woodpale", 7) for i in range(17)]
    wheels(b, (-L * .3, 0, L * .3), .42, wheel); buffers(b, L); return b

def coach(m="p_red", band="p_cream", roofm="p_grey", L=8.0, style="classic", low=None, n=7, m2=None):
    """classic: windows in a row. panorama: glass that turns into the roof. post, sleeper"""
    b = MB(); W = 2.16; b.box(0, 0, .80, L - .1, 1.8, .22, "iron"); b.box(0, 0, 1.32, L, W, .92, low or m); zt = 2.98
    if style == "panorama":
        b.box(0, 0, 2.1, L - .06, W - .04, .85, "pane"); P = [(-W / 2 + .02, 2.45), (-W / 2 + .30, 2.98), (-.52, 3.16), (.52, 3.16), (W / 2 - .30, 2.98), (W / 2 - .02, 2.45)]; b.prism(P, -L / 2 + .04, L / 2 - .04, "pane", "x"); b.box(0, 0, 3.18, L - .3, .92, .10, roofm)
        for i in range(n + 1): x = (i / n - .5) * (L - .14); [b.box(x, s * (W / 2 - .01), 2.1, .11, .05, .78, m) for s in (-1, 1)]; [b.tube((x, s * (W / 2 - .02), 2.45), (x, s * (W / 2 - .30), 3.0), .05, .05, m, 5) for s in (-1, 1)]; [b.tube((x, s * (W / 2 - .30), 3.0), (x, s * .5, 3.18), .05, .05, m, 5) for s in (-1, 1)]
        for e in (-1, 1): b.box(e * (L / 2 - .05), 0, 2.2, .12, W, 1.0, m); b.prism([(p[0], p[1]) for p in P], e * (L / 2) - .06, e * (L / 2) + .02, m, "x")
        [b.box(0, s * (W / 2 + .01), 1.70, L, .03, .10, band) for s in (-1, 1)]
    else:
        b.box(0, 0, 2.24, L, W - .02, .98, m2 or m); w = (L - 1.7) / n
        for i in range(n): x = (i + .5) * w - (L - 1.7) / 2; [b.box(x, s * (W / 2 - .01), 2.24, w * .70, .07, .68, "cabin") for s in (-1, 1)]; [b.box(x, s * (W / 2 + .008), 2.60, w * .78, .05, .06, band) for s in (-1, 1)]
        for e in (-1, 1): [b.box(e * (L / 2 - .46), s * (W / 2), 1.92, .56, .06, 1.70, low or m) for s in (-1, 1)]; [b.box(e * (L / 2 - .46), s * (W / 2 + .03), 2.28, .36, .05, .62, "cabin") for s in (-1, 1)]; b.box(e * (L / 2 + .05), 0, 1.9, .16, 1.0, 1.9, "iron")
        for z, h in ((1.76, .09), (.92, .06)): [b.box(0, s * (W / 2 + .015), z, L, .03, h, band) for s in (-1, 1)]
        roof(b, L + .22, W, 2.74, .48, roofm); [b.box((i - 1.5) * L * .23, 0, 3.26, .5, .32, .16, roofm) for i in range(4)]
    bogie(b, -L * .31); bogie(b, L * .31); b.box(0, 0, .55, L * .3, 1.4, .34, "iron"); return b

def van(m="p_brown", L=6.4, kind="box", roofm="p_grey", band=None):
    b = MB(); b.box(0, 0, .82, L, 1.95, .20, "iron")
    if kind == "box":
        b.box(0, 0, 1.85, L - .1, 2.1, 1.85, m); roof(b, L + .1, 2.1, 2.76, .40, roofm)
        for i in range(8): [b.box((i / 7 - .5) * (L - .3), s * 1.06, 1.85, .08, .05, 1.8, "wood") for s in (-1, 1)]
        [b.box(0, s * 1.09, 1.80, 1.6, .06, 1.6, band or "wood2") for s in (-1, 1)]; [b.box(L * .34, s * 1.08, 2.4, .7, .04, .34, "cabin") for s in (-1, 1)]
    if kind == "logs":
        for i in range(3): [b.box((i - 1) * L * .38, s * 1.0, 1.6, .12, .12, 1.5, "iron") for s in (-1, 1)]
        for r, k in ((0, 4), (1, 3), (2, 2)): [b.tube((-L / 2 + .15, (j - (k - 1) / 2) * .47, 1.16 + r * .41), (L / 2 - .15, (j - (k - 1) / 2) * .47, 1.16 + r * .41), .235, .22, "woodpale" if (j + r) % 3 else "wood2", 10) for j in range(k)]
    if kind == "open": b.box(0, 0, 1.45, L - .1, 2.05, 1.05, m); b.box(0, 0, 2.0, L - .3, 1.85, .1, "ballast"); [b.ball(random.Random(i).uniform(-L / 2 + .5, L / 2 - .5), random.Random(i + 50).uniform(-.7, .7), 2.0, .28, "ballast", 6, rnd=.4, seed=i) for i in range(22)]
    if kind == "tank": b.tube((-L / 2 + .2, 0, 1.75), (L / 2 - .2, 0, 1.75), .92, .92, m, 20); b.lathe([(.3, 2.6), (.3, 2.95), (0, 3.0)], "iron", 12); [b.tube((x - .05, 0, 1.75), (x + .05, 0, 1.75), .95, .95, "iron", 20) for x in (-1.6, 0, 1.6)]
    wheels(b, (-L * .30, L * .30), .42); buffers(b, L); return b

def electric(m="p_green", band="p_cream", L=8.0, kind="nose", low=None, roofm="p_grey"):
    b = MB(); W = 2.16
    if kind == "nose":   # a tall cab between two long bonnets
        b.box(0, 0, .85, L, 1.95, .26, "iron"); q = 2.35
        for e in (-1, 1):
            c = e * (L / 2 - q / 2); b.box(c, 0, 1.62, q, 1.72, 1.36, m); b.prism([(-.86, 2.30), (-.60, 2.52), (.60, 2.52), (.86, 2.30)], c - q / 2, c + q / 2, m, "x"); [b.box(c, s * .87, 1.62, q - .5, .05, .72, "iron") for s in (-1, 1)]; [b.box(c, s * .89, 1.35 + .16 * i, q - .55, .05, .05, band) for s in (-1, 1) for i in range(4)]; b.box(e * (L / 2 - .02), 0, 2.1, .06, 1.6, .12, band); wheels(b, (c - .75, c, c + .75), .46); [b.box(c, s * 1.02, .46, 1.7, .06, .12, "steel") for s in (-1, 1)]
        cw = L - 2 * q + .1; b.box(0, 0, 1.62, cw, W, 1.4, m); b.box(0, 0, 2.62, cw, W - .04, .75, "cabin"); [b.box(e * (cw / 2 - .04), s * (W / 2 - .04), 2.62, .14, .12, .78, m) for e in (-1, 1) for s in (-1, 1)]; [b.box(0, s * (W / 2 - .02), 2.62, .16, .08, .78, m) for s in (-1, 1)]; roof(b, cw + .5, W, 2.98, .36, roofm, .12); [b.box(0, s * (W / 2 + .015), 2.2, cw, .03, .10, band) for s in (-1, 1)]; top = 3.35; b.tube((L / 2, 0, 1.95), (L / 2 + .04, 0, 1.95), .17, .17, "headlamp", 12); lamps(b, L / 2 - .02, 1.16, .62)
    else:
        P = lambda k: [(-L / 2 + (.0 if k else .0), .72), (L / 2, .72), (L / 2 + .10, 1.6), (L / 2 - .15, 2.0), (L / 2 - .55, 2.95), (L / 2 - .9, 3.12), (-L / 2 + .9, 3.12), (-L / 2 + .55, 2.95), (-L / 2 + .15, 2.0), (-L / 2 - .10, 1.6)] if kind == "modern" else [(-L / 2, .72), (L / 2, .72), (L / 2 + .06, 1.9), (L / 2 - .22, 2.92), (L / 2 - .5, 3.08), (-L / 2 + .5, 3.08), (-L / 2 + .22, 2.92), (-L / 2 - .06, 1.9)]
        b.prism(P(1), -W / 2, W / 2, m)
        for e in (-1, 1):
            if kind == "modern": b.prism([(e * (L / 2 - .10), 2.04), (e * (L / 2 - .46), 2.86), (e * (L / 2 - .60), 2.86), (e * (L / 2 - .30), 2.04)][::e], -.92, .92, "cabin")
            else: b.prism([(e * (L / 2 + .07), 2.02), (e * (L / 2 - .15), 2.80), (e * (L / 2 - .30), 2.80), (e * (L / 2 - .10), 2.02)][::e], -.90, .90, "cabin"); b.box(e * (L / 2 - .03), 0, 2.4, .2, .10, .8, m)
            [b.box(e * (L / 2 - 1.05), s * (W / 2), 2.36, .62, .05, .60, "cabin") for s in (-1, 1)]
        for i in range(4): [b.box((i - 1.5) * .95, s * (W / 2), 2.42, .62, .05, .42, "iron") for s in (-1, 1)]
        [b.box(0, s * (W / 2 + .012), 1.55, L + .05, .03, .22, band) for s in (-1, 1)]; [b.box(0, s * (W / 2 + .012), .95, L - .1, .03, .34, low or band) for s in (-1, 1)]; bogie(b, -L * .29, .44); bogie(b, L * .29, .44); lamps(b, L / 2 + .0, 1.28, .70); b.box(0, 0, 3.14, L * .62, 1.3, .12, roofm); top = 3.2; b.tube((L / 2 - .42, 0, 2.98), (L / 2 - .24, 0, 2.98), .13, .15, "headlamp", 10)
    for x in ((-L * .27, L * .27) if kind != "nose" else (0,)): b.box(x, 0, top + .06, .9, .8, .08, "iron"); b.tube((x - .35, -.35, top + .1), (x + .35, 0, top + .55), .035, .035, "iron", 5); b.tube((x - .35, .35, top + .1), (x + .35, 0, top + .55), .035, .035, "iron", 5); b.tube((x + .35, 0, top + .55), (x - .1, 0, top + .95), .035, .035, "iron", 5); b.box(x - .1, 0, top + .98, .12, 1.25, .05, "copper")
    buffers(b, L - .3) if kind != "modern" else None; return b

def plough():
    b = MB(); L = 6.2; b.box(0, 0, .85, L, 1.95, .26, "iron"); b.box(-.5, 0, 1.95, L - 1.4, 2.1, 1.95, "p_orange"); [b.box(-.5, s * 1.06, 1.35, L - 1.4, .03, .3, "p_black") for s in (-1, 1)]; b.push(-.5, 0, 0); roof(b, L - 1.1, 2.1, 2.90, .4, "p_grey"); b.pop(); b.box(L / 2 - 1.18, 0, 2.45, .10, 1.7, .62, "cabin"); [b.box(-.5 + i * 1.3, s * 1.06, 2.35, .7, .05, .55, "cabin") for i in (-1, 0, 1) for s in (-1, 1)]
    f = L / 2 - .9   # a double share, bent outwards
    for s in (-1, 1):
        vs = [(f + 1.75, 0, .10), (f + 1.35, 0, 1.15), (f + 1.55, 0, 2.05), (f - .1, s * 1.55, .10), (f - .15, s * 1.25, 1.15), (f + .25, s * 1.75, 2.15)]; q = [(0, 3, 4, 1), (1, 4, 5, 2)]; b.add(vs, q if s > 0 else [t[::-1] for t in q], "p_yellow"); b.add([(v[0] - .10, v[1], v[2]) for v in vs], [t[::-1] for t in q] if s > 0 else q, "p_yellow")
    b.lathe([(.22, 3.2), (.2, 3.6), (.26, 3.62)], "iron", 10, -1.6, .4); wheels(b, (-1.9, -.4, 1.1), .46); lamps(b, L / 2 - 1.1, 3.12, .5); b.ball(L / 2 - 1.6, 0, 3.42, .16, "p_orange", 8); return b

def rack_car():
    b = MB(); L = 6.6; W = 1.95; b.box(0, 0, .75, L - .3, 1.6, .24, "iron"); b.box(0, 0, 1.30, L, W, .92, "p_red"); b.box(0, 0, 2.15, L - .04, W - .04, .85, "cabin"); [b.box((i / 6 - .5) * (L - .12), s * (W / 2 - .02), 2.15, .13, .06, .86, "p_cream") for i in range(7) for s in (-1, 1)]; [b.box(e * (L / 2 - .02), y, 2.15, .08, .12, .86, "p_cream") for e in (-1, 1) for y in (-.9, 0, .9)]; [b.box(0, s * (W / 2 + .01), 1.72, L, .03, .12, "p_cream") for s in (-1, 1)]; roof(b, L + .3, W, 2.58, .36, "p_grey"); wheels(b, (-1.9, 1.9), .42); lamps(b, L / 2, 1.1, .6); return b

# id, vehicles from the engine back, chimney place for steam (x, z) or None, speed
def fleet():
    paints(); C = coach
    return {
     "pioneer":  [steam(), tender(), C("p_burgundy", "p_cream", "p_grey"), C("p_burgundy", "p_cream", "p_grey"), C("p_burgundy", "p_cream", "p_grey")],
     "glacier":  [electric("p_red", "p_white", kind="box", low="p_red"), C("p_red", "p_white", "p_white", 8.4, "panorama"), C("p_red", "p_white", "p_white", 8.4, "panorama"), C("p_red", "p_white", "p_white", 8.4, "panorama")],
     "emerald":  [electric("p_green", "p_cream", 8.6, "nose"), C("p_green", "goldless" if False else "p_cream", "p_grey", m2="p_cream"), C("p_green", "p_cream", "p_grey", m2="p_cream"), C("p_green", "p_cream", "p_grey", m2="p_cream")],
     "royal":    [steam("p_navy", "p_goldp", cab="p_navy", band="p_goldp", wheel="p_navy", dome="p_goldp"), tender("p_navy", "p_goldp", "p_navy"), C("p_navy", "p_goldp", "p_silver", n=5), C("p_navy", "p_goldp", "p_silver", n=5), C("p_navy", "p_goldp", "p_silver", n=5)],
     "snow":     [plough(), electric("p_orange", "p_black", 7.6, "box", low="p_orange")],
     "timber":   [steam("p_deepgreen", "brass", cab="p_deepgreen", wheel="iron", drivers=4, r=.90), tender("p_deepgreen", "brass", "iron"), van(kind="logs"), van(kind="logs"), van("p_grey", kind="open"), van("p_brown", 5.6)],
     "christmas": [steam("p_red", "p_goldp", cab="p_red", band="p_goldp", wheel="p_deepgreen", dome="p_goldp", chimney="p_goldp"), tender("p_red", "p_goldp", "p_deepgreen", "wood"), C("p_deepgreen", "p_goldp", "p_white"), C("p_red", "p_goldp", "p_white"), C("p_deepgreen", "p_goldp", "p_white")],
     "arrow":    [electric("p_silver", "p_red", 9.0, "modern", low="p_grey"), C("p_silver", "p_red", "p_silver", 8.6, "panorama"), C("p_silver", "p_red", "p_silver", 8.6, "panorama"), C("p_silver", "p_red", "p_silver", 8.6, "panorama")],
     "golden":   [steam("p_goldp", "p_white", cab="p_burgundy", band="p_burgundy", wheel="p_burgundy", dome="p_white", r=.92, chimney="p_burgundy"), tender("p_burgundy", "p_goldp"), C("p_burgundy", "p_goldp", "p_goldp", m2="p_cream"), C("p_burgundy", "p_goldp", "p_goldp", m2="p_cream"), C("p_burgundy", "p_goldp", "p_goldp", m2="p_cream")],
     "mail":     [electric("p_yellow", "p_black", 7.6, "box", low="p_black"), van("p_yellow", 6.6, "box", "p_grey", "p_black"), van("p_yellow", 6.6, "box", "p_grey", "p_black"), C("p_yellow", "p_black", "p_grey", 7.4, n=5)],
     "copper":   [steam("p_copper", "brass", 6.2, .78, "wood2", "brass", 2, "p_burgundy", "p_copper", "iron", old=True), tender("wood2", "brass", "p_burgundy", "wood", 3.4), C("wood2", "p_cream", "p_cream", 6.4, n=5), C("wood2", "p_cream", "p_cream", 6.4, n=5), C("wood2", "p_cream", "p_cream", 6.4, n=5)],
     "twilight": [electric("p_plum", "p_goldp", kind="box", low="p_navy"), C("p_plum", "p_goldp", "p_navy", low="p_navy"), C("p_plum", "p_goldp", "p_navy", low="p_navy"), C("p_plum", "p_goldp", "p_navy", low="p_navy")],
     "lakeside": [electric("p_teal", "p_cream", 8.6, "nose"), C("p_cream", "p_teal", "p_grey", low="p_teal"), C("p_cream", "p_teal", "p_grey", low="p_teal")],
     "granite":  [electric("p_grey", "p_yellow", 8.0, "box", low="p_black"), van("p_silver", 6.4, "tank"), van("p_white", 6.4, "tank"), van("p_grey", kind="open"), van("p_blue", 6.0)],
     "rack":     [rack_car()]}
LENGTH = {}   # set when built

def stock(col):
    """the meshes of each train, with the length and the wheel base of each vehicle"""
    out = {}
    for n, V in fleet().items():
        L = []
        for i, b in enumerate(V):
            xs = [v.x for v in b.v]; a, e = min(xs), max(xs); o = b.obj("%s_%d" % (n, i), col, .022); o.hide_render = True; L.append((o, a, e))
        out[n] = L; LENGTH[n] = sum(e - a + .12 for _, a, e in L)
    return out

def place(line, d, vehicles, lift=.03):
    """d: where the front buffer stands, measured along the line. Each vehicle rests with 2 points on the curve"""
    front = d
    for o, a, e in vehicles:
        L = e - a; mid = front - L / 2; w = L * .30; p, q = line.at(mid - w), line.at(mid + w); c = (p + q) / 2; t = q - p; yaw = math.atan2(t[1], t[0]); pitch = -math.atan2(t[2], math.hypot(t[0], t[1])); off = (a + e) / 2
        M = Matrix.Translation((c[0], c[1], c[2] + lift)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y") @ Matrix.Translation((-off, 0, 0)); o.matrix_world = M; o.hide_render = False; front -= L + .12
    return front
def hide(vehicles):
    for o, *_ in vehicles: o.hide_render = True
