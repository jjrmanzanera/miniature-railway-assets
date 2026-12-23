# People, animals, boats and what comes on special days. Each stands at one place of the map
import math, random
from kit import *
import build as B, geo

def beast(kind):
    b = MB(); q = {"deer": (.62, .20, .30, .62, "brown"), "cow": (.80, .30, .42, .50, "cowm"), "ibex": (.55, .20, .28, .46, "p_grey"), "fox": (.40, .11, .15, .22, "p_orange")}[kind]
    L, W, H, leg, m = q; m = {"brown": "furb", "cowm": "furw", "p_grey": "furg", "p_orange": "furo"}[m]; b.ball(0, 0, leg + H * .55, H * .62, m, 12, 1, L / H * 1.15, W / H * 1.35)
    for x in (-1, 1):
        for s in (-1, 1): b.tube((x * L * .55, s * W * .55, 0), (x * L * .50, s * W * .5, leg + .1), .045 if kind != "cow" else .07, .07 if kind != "cow" else .10, m, 6)
    nx, nz = L * .80, leg + H * (1.25 if kind != "cow" else .62); b.tube((L * .5, 0, leg + H * .5), (nx, 0, nz), W * .52, W * .32, m, 8); b.ball(nx + .10, 0, nz + .05, W * .52, m, 9, .85, 1.45, .8); [b.tube((nx + .02, s * W * .3, nz + .10), (nx - .03, s * W * .75, nz + .24), .035, .01, m, 5) for s in (-1, 1)]
    if kind == "deer": [[b.tube(p, q, .025, .015, "woodpale", 5) for p, q in (((nx, s * .07, nz + .15), (nx - .10, s * .26, nz + .48)), ((nx - .10, s * .26, nz + .48), (nx + .08, s * .36, nz + .74)), ((nx - .05, s * .17, nz + .32), (nx + .16, s * .22, nz + .50)), ((nx - .10, s * .26, nz + .48), (nx - .26, s * .34, nz + .66)))] for s in (-1, 1)]
    if kind == "ibex": [[b.tube((nx - .02 - .34 * math.sin(i * .35), s * .07, nz + .12 + .34 * (1 - math.cos(i * .35)) + .2 * math.sin(i * .35)), (nx - .02 - .34 * math.sin((i + 1) * .35), s * .09, nz + .12 + .34 * (1 - math.cos((i + 1) * .35)) + .2 * math.sin((i + 1) * .35)), .05 - .008 * i, .042 - .008 * i, "wood", 6) for i in range(5)] for s in (-1, 1)]
    if kind == "cow": [b.ball(x, s * W * .62, leg + H * .7, .17, "furb", 7, 1, 1.4, .6) for x, s in ((-.3, 1), (.3, -1), (.1, 1), (-.4, -1))]; b.ball(nx + .02, 0, nz - .22, .07, "gold", 7)
    if kind == "fox": b.tube((-L * .5, 0, leg + .06), (-L * 1.35, 0, leg - .02), .05, .11, m, 7); b.ball(-L * 1.4, 0, leg - .02, .09, "furw", 7)
    return b
def bird(k=1.0, m="furw", flap=.35):
    b = MB(); b.ball(0, 0, 0, .13 * k, m, 7, .8, 1.9); [b.add([(.12 * k, 0, .02), (-.12 * k, 0, .02), (-.10 * k, s * .55 * k, flap * k), (.02 * k, s * .60 * k, flap * k), (-.12 * k, s * 1.05 * k, flap * k * .55)], [(0, 1, 2, 3), (3, 2, 4), (3, 2, 1, 0), (4, 2, 3)], m) for s in (-1, 1)]; return b
def swan(m="furw"):
    b = MB(); b.ball(0, 0, .14, .26, m, 10, .8, 1.55); b.tube((.28, 0, .18), (.40, 0, .56), .07, .05, m, 7); b.ball(.44, 0, .60, .08, m, 7, .9, 1.3); b.tube((.52, 0, .59), (.62, 0, .55), .03, .01, "p_orange", 5); return b
def balloon(a="cloth", c="cloth2"):
    b = MB(); n = 16; pr = [(.35, 0), (1.0, 1.1), (1.75, 2.6), (1.95, 3.6), (1.75, 4.6), (1.1, 5.3), (0, 5.55)]
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; vs = [(r * math.cos(t), r * math.sin(t), z + 1.5) for r, z in pr for t in (a0, a1)]; b.add(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pr) - 1)], a if i % 2 else c, True)
    b.box(0, 0, .35, .8, .8, .6, "woodpale"); [b.tube((x * .36, y * .36, .6), (x * .30, y * .30, 1.55), .025, .025, "wood", 4) for x in (-1, 1) for y in (-1, 1)]; b.ball(0, 0, 1.45, .16, "lamp", 6); [b.push(x, 0, .5, 0, 0, 0, .85) or b.ball(0, 0, .55, .18, "skin", 7) or b.pop() for x in (-.18, .2)]; return b
def snowman():
    b = MB(); b.ball(0, 0, .42, .5, "snowpack", 12); b.ball(0, 0, 1.08, .36, "snowpack", 12); b.ball(0, 0, 1.6, .25, "snowpack", 12); b.tube((0, -.2, 1.6), (0, -.5, 1.56), .05, .01, "p_orange", 6); b.lathe([(.32, 1.78), (.32, 1.82), (.19, 1.83), (.18, 2.12), (0, 2.13)], "iron", 12); b.tube((0, 0, 1.33), (0, 0, 1.42), .27, .27, "cloth", 12); [b.tube((s * .3, 0, 1.15), (s * .85, -.1, 1.5), .03, .02, "wood", 5) for s in (-1, 1)]; return b
def xtree():
    R = random.Random(2); b = B.fir(R, 6.4, 1.9, 9, "fir"); 
    for i in range(110): t = R.random() ** .8; a = R.random() * 6.28; r = 1.9 * (1 - t) ** .82 * .92 + .12; b.ball(r * math.cos(a), r * math.sin(a), 6.4 * (.10 + .78 * t) + .1, .085, ["lampx", "gold", "xred", "lampx"][i % 4], 6)
    b.push(0, 0, 6.9, 0, math.pi / 2); b.prism([(.42 * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), .42 * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)], -.06, .06, "lampx", "y"); b.pop(); return b
def people(n, seed, spread, coat=None):
    R = random.Random(seed); b = MB()
    for i in range(n): b.push(R.uniform(-spread[0], spread[0]), R.uniform(-spread[1], spread[1]), 0, R.random() * 6.28); q = B.person(R, coat); b.pop(); [None]; M = Matrix.Translation((R.uniform(-spread[0], spread[0]), R.uniform(-spread[1], spread[1]), 0)); add_mesh(b, q, M)
    return b
def add_mesh(b, q, M):
    """puts one builder into another"""
    o = len(b.v); b.v += [M @ v for v in q.v]; b.tip += q.tip; b.pane += [p + b.np for p in q.pane]; b.np += q.np; names = [b._mi(n) for n in q.names]; b.f += [[o + i for i in f] for f in q.f]; b.m += [names[m] for m in q.m]; b.sm += q.sm; b.uv += q.uv
def cyclist():
    b = MB(); [b.push(x, 0, .3) or b.lathe([(0, 0)], "iron", 3) or b.pop() for x in ()]
    for x in (-.42, .42): [b.tube((x + .28 * math.cos(i * .524), 0, .3 + .28 * math.sin(i * .524)), (x + .28 * math.cos((i + 1) * .524), 0, .3 + .28 * math.sin((i + 1) * .524)), .035, .035, "iron", 5) for i in range(12)]
    b.tube((-.42, 0, .3), (0, 0, .3), .03, .03, "cloth", 5); b.tube((0, 0, .3), (.32, 0, .75), .03, .03, "cloth", 5); b.tube((.42, 0, .3), (.32, 0, .85), .03, .03, "cloth", 5); b.tube((-.12, 0, .72), (.32, 0, .75), .03, .03, "cloth", 5); b.tube((-.1, 0, .75), (.12, 0, 1.25), .13, .15, "p_yellow", 8); b.ball(.18, 0, 1.45, .14, "skin", 8); b.tube((.1, 0, 1.2), (.34, 0, .92), .045, .04, "p_yellow", 5); b.tube((-.08, 0, .75), (.05, .06, .3), .06, .05, "p_navy", 5); b.lathe([(.16, 1.5), (.1, 1.6), (0, 1.62)], "p_red", 8, .18); return b
def cart():
    b = MB(); b.box(0, 0, .55, 1.7, .9, .5, "p_green"); b.box(.55, 0, 1.1, .8, .86, .7, "p_green"); b.box(.62, 0, 1.18, .7, .9, .42, "cabin"); b.box(-.45, 0, .95, .85, .7, .4, "hay"); [b.tube((x, s * .45, .26), (x, s * .52, .26), .26, .26, "iron", 10) for x in (-.55, .55) for s in (-1, 1)]; return b
def steamer():
    b = MB(); n = 13; v = []; L, W = 6.4, 1.7
    for zz, k in ((-.15, .7), (.75, 1.0)):
        for i in range(n): t = i / (n - 1) * 2 - 1; q = W / 2 * (1 - abs(t) ** 3) * k + .03; v += [(t * L / 2, -q, zz + .18 * t * t * (zz > 0)), (t * L / 2, q, zz + .18 * t * t * (zz > 0))]
    b.add(v, [(i * 2, i * 2 + 2, i * 2 + n * 2 + 2, i * 2 + n * 2) for i in range(n - 1)] + [(i * 2 + 1, i * 2 + 1 + n * 2, i * 2 + n * 2 + 3, i * 2 + 3) for i in range(n - 1)] + [(n * 2 + i * 2, n * 2 + i * 2 + 2, n * 2 + i * 2 + 3, n * 2 + i * 2 + 1) for i in range(n - 1)], "p_white", True)
    b.box(0, 0, 1.12, 3.7, 1.15, .75, "p_white"); b.box(0, 0, 1.18, 3.5, 1.19, .36, "cabin"); b.box(0, 0, 1.54, 4.1, 1.45, .09, "p_burgundy"); b.box(.9, 0, 1.85, .9, .9, .6, "p_white"); b.box(.92, 0, 1.92, .92, .94, .28, "cabin"); b.box(.9, 0, 2.2, 1.1, 1.1, .08, "p_burgundy"); b.tube((-.35, 0, 1.55), (-.42, 0, 2.7), .2, .2, "p_burgundy", 12); b.tube((-.41, 0, 2.5), (-.42, 0, 2.74), .215, .215, "iron", 12); [b.tube((-.2, s * .88, .55), (-.2, s * 1.05, .55), .62, .62, "p_burgundy", 16) for s in (-1, 1)]; b.tube((2.7, 0, .8), (2.7, 0, 1.9), .03, .03, "gold", 5); b.box(-2.95, 0, 1.35, .04, .04, .9, "gold"); b.box(-3.2, 0, 1.6, .5, .03, .32, "cloth"); return b
def lights_castle():
    b = MB(); R = random.Random(3)
    for a, c, n in (((-6.4, -5.2, 5.0), (6.2, -5.4, 4.8), 16), ((-6.4, -5.2, 5.0), (-.2, -.6, 9.8), 12), ((6.2, -5.4, 4.8), (.9, -.6, 9.8), 12)):
        for i in range(n + 1): u = i / n; p = [a[k] + (c[k] - a[k]) * u for k in range(3)]; p[2] -= 1.1 * math.sin(math.pi * u); b.ball(*p, .15, ["lampx", "xred", "xgreen", "xblue"][i % 4], 6)
    return b
def scaffold():
    b = MB(); [b.tube((x, y, -7), (x, y, 1.2), .06, .06, "woodpale", 5) for x in (-2, -.7, .7, 2) for y in (-.5, .5)]; [b.box(0, 0, z, 4.6, 1.3, .09, "woodpale") for z in (-5, -3, -1, .9)]; [b.tube((-2, -.5, z), (2, -.5, z + 2), .04, .04, "woodpale", 5) for z in (-5, -3, -1)]; add_mesh(b, people(3, 4, (1.7, .3), "p_yellow"), Matrix.Translation((0, 0, .95))); return b

def lifelib():
    mat("furb", (.23, .115, .055), .9, bump=.3, scale=14); mat("furw", (.80, .77, .72), .85, bump=.2, scale=12); mat("furg", (.28, .25, .22), .9, bump=.3, scale=14); mat("furo", (.52, .17, .035), .9, bump=.3, scale=14); mat("black", (.03, .03, .035), .8)
    mat("lampx", (1, .85, .55), .4, emit=(1.0, .66, .26, 9.0, 1)); mat("xred", (.7, .03, .03), .3, emit=(1, .06, .04, 5.0, 1)); mat("xgreen", (.03, .4, .1), .3, emit=(.08, 1, .25, 3.0, 1)); mat("xblue", (.05, .15, .6), .3, emit=(.15, .4, 1, 4.0, 1))

def cast():
    """name -> builder, place (x, y, height over the ground or water; None: on the ground), turn, size"""
    lifelib(); g = geo.ground; at = lambda x, y, dz=0: (x, y, g(x, y) + dz); R = random.Random(1); boat, sail = B.boat("row"), B.boat("sail")
    herd = MB(); [add_mesh(herd, beast("cow"), Matrix.Translation((x, y, g(-1.4 + x, 16.0 + y) - g(-1.4, 16.0))) @ Matrix.Rotation(r, 4, "Z")) for x, y, r in ((0, 0, .3), (1.9, 1.3, 2.6), (-2.4, .8, -.4), (-.6, 2.4, .9))]
    deer = MB(); [add_mesh(deer, beast("deer"), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Scale(k, 4)) for x, y, r, k in ((0, 0, .5, 1.15), (1.7, .5, 2.8, .9))]
    ibex = MB(); [add_mesh(ibex, beast("ibex"), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, "Z")) for x, y, r in ((0, 0, .3), (1.3, .5, -.6))]
    ducks = MB(); [add_mesh(ducks, swan("furw" if i < 2 else "furb"), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Scale(k, 4)) for i, (x, y, r, k) in enumerate(((0, 0, .3, 1.35), (1.3, .6, .5, 1.25), (-1.3, .9, .2, .7), (-1.9, .4, .1, .65), (-.8, 1.5, .4, .65)))]
    flock = MB(); [add_mesh(flock, bird(.8, "black" if i % 3 else "furw", R.uniform(-.1, .5)), Matrix.Translation((R.uniform(-3.5, 3.5), R.uniform(-1, 1), R.uniform(-1.6, 1.6))) @ Matrix.Rotation(R.uniform(-.4, .4), 4, "Z")) for i in range(9)]
    row = MB(); add_mesh(row, boat, Matrix()); add_mesh(row, B.person(R, "p_yellow"), Matrix.Translation((-.3, 0, .1)) @ Matrix.Scale(.85, 4)); add_mesh(row, B.person(R, "cloth"), Matrix.Translation((.6, 0, .1)) @ Matrix.Scale(.85, 4))
    skate = people(8, 6, (3.6, .9)); y0 = -28.4 - 2.95
    return {"cows": (herd, at(-1.4, 16.0), 0, 1), "deer": (deer, at(-7.5, -40.5), 0, 1.25), "deerhigh": (deer, at(16.5, 40.0), 2.2, 1.7), "ibex": (ibex, at(20.8, 38.4), 0, 1.6), "fox": (beast("fox"), at(1.2, -40.2), .5, 1.6), "swans": (ducks, (17, -20, .02), .2, 1.1), "birds": (flock, (-4, -12, 14), .2, 1.2), "birdshigh": (flock, (14, 40, 27), -.2, 1.4),
            "rowboat": (row, (13.5, -10, .02), .35, 1.15), "sail": (sail, (20.5, -7.5, .02), -.35, 1.1), "steamer": (steamer(), (11.6, -14.6, .02), .12, 1.05), "walkers": (people(3, 9, (.9, .5)), at(8.4, -28.6), 0, 1.1), "hikers": (people(4, 12, (1.2, .4), "p_red"), at(27.0, 5.6), 0, 1.3), "travellers": (people(9, 14, (4.6, .55)), (-12.6, y0, 1.70), 0, 1.1), "square": (people(10, 21, (2.9, 2.3)), at(-17.3, -17.6), 0, 1.1), "cyclist": (cyclist(), at(20.5, -28.2), .5, 1.35), "cart": (cart(), at(-7.2, -27.6), .1, 1.25),
            "balloon": (balloon(), (-3.5, 14, 21), 0, 1.25), "balloon2": (balloon("p_teal", "p_cream"), (19, 34, 26), .3, 1.1), "snowman": (snowman(), at(-6.4, -26.0), .2, 1.15), "xtree": (xtree(), at(12.6, -30.9), 0, 1.0), "castlelights": (lights_castle(), (33.6, 16, 13.2), -.12, 1), "scaffold": (scaffold(), (8.6, 25.7, 10.4), 0, 1)}
