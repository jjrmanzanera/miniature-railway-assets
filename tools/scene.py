# Puts the whole valley together for one season and one age, and renders its light in separate parts
import sys, os, math, random, time, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
import geo
from geo import ss, fbm, perlin
from kit import *
import build as B

W, H = 1092, 1144
STAGES = [0, 7, 15, 30, 60, 90, 120, 180, 270, 365]
# season -> snow on things, snow on land, leaves
SEASONS = {"winter": (1.0, 1.0), "thaw": (.18, .42), "spring": (0, .0), "summer": (0, 0), "autumn": (0, 0), "late": (.40, .60)}

# x, y, room, kind, turn, day it is built
HOUSES = [
 (-29.6, -21.6, 4.0, 0, .16, 0), (-22.6, -20.8, 4.0, 1, -.04, 0), (-10.6, -21.8, 4.0, 2, -.14, 0), (-30.2, -10.6, 4.0, 3, .20, 0), (-23.6, -10.4, 3.8, 4, .06, 0), (-9.6, -11.4, 4.0, 5, -.20, 0),
 (-28.4, -1.2, 4.0, 1, .12, 7), (-11.2, -3.2, 3.8, 0, -.10, 0), (-22.6, 5.8, 3.9, 2, .05, 0), (-10.4, 6.0, 3.9, 3, -.12, 0), (-29.4, 6.6, 3.7, 5, .22, 0),
 (-30.2, 19.0, 3.8, 4, .15, 7), (-23.4, 20.6, 3.8, 0, .04, 7), (-11.6, 20.4, 3.8, 1, -.10, 7), (-4.4, 5.6, 3.4, 4, -.25, 0), (-3.6, -20.6, 3.6, 3, -.22, 7),
 (39.6, -4.4, 3.8, 2, -.3, 365), (-40.6, 6.4, 3.6, 1, .3, 365), (-39.8, 16.0, 3.6, 5, .25, 365), (-41.4, -8.4, 3.6, 3, .32, 365)]
CHURCH = (-16.6, -6.6 + 1.4, 5.2)
SPECIAL = {"stationA": (-13.6, -28.4, 5.0), "halt": (-20.8, 32.6, 4.0), "summit": (-22.4, 60.4, 4.4), "hidst": (28.6, 55.6, 3.6), "hid1": (20.6, 58.4, 3.2), "hid2": (36.0, 57.6, 3.3), "hid3": (25.0, 61.4, 3.0), "mill": (-27.0, -44.4, 5.0), "depot": (24.4, -42.6, 4.0), "farm": (21.0, 14.8, 3.6), "boathouse": (28.6, -21.8, 2.6), "hotel": (24.4, 16.6, 0)}
STATION_Y = SPECIAL["stationA"][1]

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); SNOW.clear(); LAMP.clear(); HEAD.clear()

def palette(season):
    P = dict(grass=(.115, .190, .040), grass2=(.185, .250, .065), high=(.150, .185, .070), dry=(.30, .26, .10))
    if season == "spring": P.update(grass=(.125, .245, .040), grass2=(.205, .315, .065), high=(.16, .23, .075), dry=(.26, .29, .10))
    if season in ("autumn", "late"): P.update(grass=(.165, .180, .045), grass2=(.270, .235, .070), high=(.255, .185, .070), dry=(.36, .235, .085))
    if season == "thaw": P.update(grass=(.150, .175, .055), grass2=(.225, .220, .085), high=(.20, .18, .085), dry=(.27, .225, .11))
    return P

def terrain(col, season):
    xs = np.arange(-74, 74.01, .17); ys = np.concatenate([np.arange(-60, 66, .17), np.arange(66, 104, .30)])
    X, Y = np.meshgrid(xs, ys); Z = geo.height(X, Y); ny, nx = X.shape
    gy, gx = np.gradient(Z, ys, xs); slope = np.hypot(gx, gy); P = palette(season); c = lambda k: np.array(P[k])[None, None]
    n1, n2, n3 = fbm(X * .10, Y * .10, 4, 3), fbm(X * .45, Y * .45, 4, 4), fbm(X * 1.7, Y * 1.7, 3, 6)
    C = c("grass") + (c("grass2") - c("grass")) * ss(-.35, .45, n1 + .5 * n2)[..., None]
    C = C + (c("high") - C) * ss(8, 22, Z + 3 * n2)[..., None]; C = C + (c("dry") - C) * (.55 * ss(.15, .6, n2 + .5 * n3))[..., None]
    # hay meadows, mown in stripes
    for px, py, rx, ry, a in ((-16, 23.5, 12, 3.4, .1), (-32, 24, 7, 4, .5), (24, 22, 6, 4, -.3), (-41, -20, 5, 9, .2)):
        dx, dy = (X - px) * math.cos(a) + (Y - py) * math.sin(a), -(X - px) * math.sin(a) + (Y - py) * math.cos(a); m = ss(1.15, .85, np.hypot(dx / rx, dy / ry) + .2 * n2); st = .5 + .5 * np.sin(dx * 3.4)
        C = C * (1 - (m * .35)[..., None]) + np.array(P["grass2"])[None, None] * (.85 + .35 * st)[..., None] * (m * .35)[..., None]
    lf = geo.lake_field(X, Y); shore = ss(1.24, 1.03, lf) * (Z < 1.3); sand = np.array((.44, .39, .29))[None, None]
    C = C + (sand * (1 + .5 * n3)[..., None] - C) * shore[..., None]
    deep = ss(1.02, .75, lf); C = C + (np.array((.10, .22, .19))[None, None] - C) * deep[..., None]
    d, rc = geo._near("river", geo.RIVER, X, Y); bank = ss(4.6, 2.2, d + n2) * (Z < rc[..., 2] + 1.6) * (Y > 5)
    C = C + (np.array((.33, .32, .29))[None, None] * (1 + .6 * n3)[..., None] - C) * (bank * .85)[..., None]
    rockc = np.array((.265, .258, .245))[None, None] * (1 + .30 * np.sin(Z * 2.6 + 3 * n2) * .5 + .55 * n3 + .25 * n2)[..., None]; warm = np.array((.33, .285, .225))[None, None]; rockc = rockc + (warm * (1 + .5 * n3)[..., None] - rockc) * (.45 * ss(-.1, .4, n1))[..., None]
    r = ss(.95, 1.45, slope + .5 * n2 + .22 * ss(16, 30, Z)); r = np.maximum(r, ss(15, 21, Z + 5 * n2) * ss(56, 66, Y)); r = r * (1 - shore)
    C = C + (rockc - C) * r[..., None]
    way = np.zeros_like(X)
    for i, (pts, hw) in enumerate(geo.PATHS):
        dd, _ = geo._near("path%d" % i, geo.catmull(pts, step=.3), X, Y); way = np.maximum(way, ss(hw * 1.35, hw * .75, dd + .22 * n2))
    plaza = ss(4.3, 3.7, np.hypot(X + 17.4, Y + 17.4) + .3 * n2); way = np.maximum(way, plaza); way *= (lf > 1.05) * (1 - r)
    C = C + (np.array((.47, .39, .275))[None, None] * (1 + .35 * n3 + .15 * n2)[..., None] - C) * (way * .92)[..., None]
    if season in ("autumn", "late"): litter = ss(.12, .5, n2 + .7 * n3) * (1 - r) * (1 - way) * (Z < 14); C = C + (np.array((.50, .22, .05))[None, None] - C) * (litter * .42)[..., None]
    # snow
    s = SEASONS[season][1]; hold = 1 - ss(1.0, 1.55, slope + .60 * n2 + .40 * n3)
    line = {"winter": -50, "late": 7.5, "thaw": 10, "spring": 19.5, "summer": 25.5, "autumn": 25.5}[season]
    top = ss(line - 2.2, line + 3.8, Z + 3.2 * n2 + 1.5 * n1) * (1 - .92 * ss(1.0, 2.0, slope + .4 * n3)); S = np.maximum(top, 0) if season != "winter" else hold
    if season in ("thaw", "late"): S = np.maximum(S, ss(.05, .35, n1 + .8 * n2 + (.20 if season == "late" else -.02)) * hold * (.95 if season == "late" else .9))
    S = S * (1 - ss(1.10, 1.02, lf)); S = S * (1 - .80 * way * (season == "winter")) * (1 - way * (season != "winter")); S = S * (1 - .55 * ss(3.2, 1.8, d) * (Y > 5)); S = np.clip(S, 0, 1)
    if s: Z = Z + .16 * S * (Z < 30) + (.05 * n3 * S)
    C = np.clip(C, .004, .95); V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    keep = Y[:-1, :-1].ravel() < 103; F = F[keep]
    me = bpy.data.meshes.new("land"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([C, S[..., None]], -1).reshape(-1, 4).astype(np.float32).ravel()); me.update(); me.validate()
    m = bpy.data.materials.new("land"); m.use_nodes = True; t = m.node_tree; L = t.links.new; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = .92; p.inputs["Specular IOR Level"].default_value = .12
    at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; g = t.nodes.new("ShaderNodeNewGeometry"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = .68; L(g.outputs["Position"], n.inputs["Vector"])
    r1 = t.nodes.new("ShaderNodeMapRange"); L(n.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = .3; r1.inputs[2].default_value = .7; r1.inputs[3].default_value = .60; r1.inputs[4].default_value = 1.42
    mu = t.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; L(at.outputs["Color"], mu.inputs[0]); L(r1.outputs[0], mu.inputs[3])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(at.outputs["Alpha"], mx.inputs[0]); L(mu.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.86, .89, .945, 1); L(mx.outputs[2], p.inputs["Base Color"])
    st = t.nodes.new("ShaderNodeMapRange"); L(at.outputs["Alpha"], st.inputs[0]); st.inputs[3].default_value = .75; st.inputs[4].default_value = .20; b = t.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .22; L(st.outputs[0], b.inputs["Strength"]); L(n.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    me.materials.append(m); o = bpy.data.objects.new("land", me); col.objects.link(o); return o

def water(col, season):
    xs = np.arange(-10, 38, .3); ys = np.arange(-31, 6, .3); X, Y = np.meshgrid(xs, ys); lf = geo.lake_field(X, Y); n = fbm(X * .22, Y * .22, 3, 22)
    k = ss(1.03, .50, lf + .10 * n)[..., None]; C = np.array((.100, .345, .300)) * (1 - k) + np.array((.010, .125, .145)) * k; ice = np.zeros_like(X)
    if season == "winter": ice = ss(.80, .93, lf + .16 * n)
    if season in ("late", "thaw"): ice = ss(.93, 1.0, lf + .16 * n) * .6
    V = np.stack([X, Y, 0 * X + .02], -1).reshape(-1, 3); ny, nx = X.shape; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    F = F[(lf[:-1, :-1].ravel() < 1.14)]
    me = bpy.data.meshes.new("lake"); me.from_pydata(V.tolist(), [], F.tolist()); a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([C, ice[..., None]], -1).reshape(-1, 4).astype(np.float32).ravel())
    m = bpy.data.materials.new("lake"); m.use_nodes = True; t = m.node_tree; L = t.links.new; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(at.outputs["Alpha"], mx.inputs[0]); L(at.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (.66, .78, .85, 1); L(mx.outputs[2], p.inputs["Base Color"]); r = t.nodes.new("ShaderNodeMapRange"); L(at.outputs["Alpha"], r.inputs[0]); r.inputs[3].default_value = .055; r.inputs[4].default_value = .42; L(r.outputs[0], p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value = .55
    g = t.nodes.new("ShaderNodeNewGeometry"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.55, 1.5, 1); L(g.outputs["Position"], mp.inputs[0]); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5; n.inputs["Detail"].default_value = 3; L(mp.outputs[0], n.inputs["Vector"]); b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .16; b.inputs["Distance"].default_value = .10; L(n.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    me.materials.append(m); o = bpy.data.objects.new("lake", me); col.objects.link(o)
    for q in me.polygons: q.use_smooth = True
    # the river and the falls
    R = geo.RIVER; lvl = R[:, 2]; L_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(R[:, :2], axis=0).T))]); T = np.gradient(R[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
    full = {"spring": 1.18, "thaw": 1.1, "summer": 1, "autumn": .92, "late": .85, "winter": .72}[season]; hw = np.interp(R[:, 1], [-1, 8, 13, 30, 40, 46, 49, 58], [3.0, 1.55, 1.6, 1.5, 1.6, 2.3, 1.35, 1.1]) * (.75 + .25 * full)
    v, c = [], []; K = 9
    for i in range(len(R)):
        for k in range(K): q = (k / (K - 1) - .5) * 2; v.append((R[i, 0] + N[i, 0] * q * hw[i], R[i, 1] + N[i, 1] * q * hw[i], max(lvl[i], .03) + .02))
    f = [(i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k) for i in range(len(R) - 1) for k in range(K - 1) if R[i, 1] < 46.0]
    me2 = bpy.data.meshes.new("river"); me2.from_pydata(v, [], f); w = bpy.data.materials.new("river"); w.use_nodes = True; t = w.node_tree; L = t.links.new; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value = .12
    g = t.nodes.new("ShaderNodeNewGeometry"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.9; n.inputs["Detail"].default_value = 9; n.inputs["Distortion"].default_value = .4; L(g.outputs["Position"], n.inputs["Vector"]); r = t.nodes.new("ShaderNodeMapRange"); L(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .60 - .04 * full; r.inputs[2].default_value = .86; mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(r.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.055, .235, .225, 1); mx.inputs[7].default_value = (.86, .93, .95, 1); L(mx.outputs[2], p.inputs["Base Color"]); b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .4; b.inputs["Distance"].default_value = .15; L(n.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"]); me2.materials.append(w)
    for q in me2.polygons: q.use_smooth = True
    col.objects.link(bpy.data.objects.new("river", me2)); rnd = random.Random(5); b = MB()
    nx_, nz_ = 90, 70; U, Q = np.meshgrid(np.linspace(-1, 1, nx_), np.linspace(0, 1, nz_)); hwf = 1.05 * full
    for layer in range(2):
        fold = perlin(U * 7 + 3 * layer, Q * .9, 41 + layer) * .55 + perlin(U * 17, Q * 1.6 + 5 * layer, 47 + layer) * .30 + perlin(U * 36, Q * 4, 52 + layer) * .12; edge = .16 * perlin(U * 0 + 5, Q * 9, 61 + layer)
        XX = 7.1 + (layer * .35 - .15) + U * hwf * (1 + 1.15 * Q ** 1.3) * (.62 if layer else 1) * (1 + edge) + .12 * perlin(U * 5, Q * 3, 66); YY = 49.4 - 2.5 * Q ** .55 - .55 * fold * (.35 + Q) - .35 * layer; ZZ = 21.30 - 15.75 * Q ** 1.12 + .10 * fold
        idx = np.arange(nx_ * nz_).reshape(nz_, nx_); gap = (perlin(U * 9 + 11 * layer, Q * 1.3, 71 + layer) + .25 * perlin(U * 30, Q * 5, 75)) < (-.36 if layer == 0 else -.10); FF = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1)[~gap[:-1, :-1]]
        b.add(np.stack([XX, YY, ZZ], -1).reshape(-1, 3).tolist(), FF.tolist(), "foam", True)
    for q in range(26): a = rnd.random() * 6.28; b.ball(7.2 + 2.1 * math.cos(a) * rnd.random(), 46.0 + .9 * math.sin(a), 5.65, rnd.uniform(.2, .55), "foam", 8, .5, rnd=.3, seed=q)
    b.obj("falls", col)
    if season in ("winter",):
        s = MB()
        for q in range(40): x = 7.1 + rnd.choice((-1, 1)) * rnd.uniform(1.25, 2.9); z = rnd.uniform(9, 20.4); s.tube((x, 47.4 - (21 - z) * .06, z), (x, 47.2 - (21 - z) * .06, z - rnd.uniform(1.2, 3.4)), rnd.uniform(.10, .24), .02, "snowpack", 7)
        s.obj("ice", col)

def track(col, line, a, e, name, bridge=None):
    b = MB(); n = int((e - a) / .5); D = np.linspace(a, e, n + 1); P = np.array([line.at(d) for d in D]); T = np.array([line.at(d + .1) - line.at(d - .1) for d in D]); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]
    prof = [(-1.62, -.62), (-1.12, -.16), (1.12, -.16), (1.62, -.62)]; v = [tuple(P[i] + N[i] * q + np.array((0, 0, z))) for i in range(n + 1) for q, z in prof]; b.add(v, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(n) for k in range(3)][::1], "ballast", True)
    for s in (-1, 1):
        prof = [(s * .75 - .055, -.10), (s * .75 - .055, .03), (s * .75 + .055, .03), (s * .75 + .055, -.10)]; v = [tuple(P[i] + N[i] * q + np.array((0, 0, z))) for i in range(n + 1) for q, z in prof]; b.add(v, [(i * 4 + k, i * 4 + k + 4, i * 4 + k + 5, i * 4 + k + 1) for i in range(n) for k in range(3)], "steel")
    m = int((e - a) / .62); R = random.Random(3)
    for i in range(m): d = a + (i + .5) * (e - a) / m; p = line.at(d); q = line.at(d + .1) - line.at(d - .1); b.push(p[0], p[1], p[2] - .13, math.atan2(q[1], q[0]) + R.uniform(-.02, .02)); b.box(0, 0, 0, .27, 2.12, .11, "sleeper"); b.pop()
    return b.obj(name, col)

def scatter(col, season, stage_day, block):
    R = random.Random(11); rs = np.random.RandomState(11); kinds = [B.fir(random.Random(i), h=[5.4, 6.2, 4.6, 5.0, 3.7, 5.8][i], r=[1.45, 1.55, 1.4, 1.2, 1.25, 1.35][i], layers=[8, 9, 7, 8, 6, 9][i], m="fir" if i % 3 else "fir2") for i in range(6)]
    store = collection("store"); src = [k.obj("fir%d" % i, store) for i, k in enumerate(kinds)]; tr = [(B.bare if season in ('winter', 'thaw') else B.tree)(random.Random(40 + i), h=[4.2, 3.6, 4.7][i], r=[1.6, 1.4, 1.75][i]).obj("tree%d" % i, store) for i in range(3)]; bu = [B.bush(random.Random(60 + i)).obj("bush%d" % i, store) for i in range(3)]; ro = [B.boulder(random.Random(80 + i)).obj("rock%d" % i, store) for i in range(4)]
    fl = [B.flowers(random.Random(90 + i), m).obj("flower%d" % i, store) for i, m in enumerate(["flowerwhite", "floweryellow", "flowerblue", "flowerpink", "flowerred"])]; tu = [B.tuft(random.Random(70 + i)).obj("tuft%d" % i, store) for i in range(3)]
    bpy.context.view_layer.layer_collection.children["store"].exclude = True
    N = 30000; x = rs.uniform(-66, 66, N); y = rs.uniform(-54, 74, N); z = geo.height(x, y); e = .4; sl = np.hypot(geo.height(x + e, y) - z, geo.height(x, y + e) - z) / e
    far = np.full(N, 99.)
    for nm, L, a, b_ in (("lake", geo.LAKESIDE, 0, 999), ("up", geo.UPPER, geo.UP_IN - 1, geo.UP_OUT + 1), ("rack", geo.RACK, geo.RACK_IN - 1, 99), ("hid", geo.HIDDEN, geo.HID_IN - 1, geo.HID_OUT + 1), ("yard", geo.YARD, 0, 99), ("depot", geo.DEPOT, 0, 99)):
        C = L.c[(L.q >= a) & (L.q <= b_)]; far = np.minimum(far, geo._near("s" + nm, C, x, y)[0])
    way = np.full(N, 99.)
    for i, (p, hw) in enumerate(geo.PATHS): way = np.minimum(way, geo._near("path%d" % i, None, x, y)[0] - hw)
    riv, _ = geo._near("river", None, x, y); lf = geo.lake_field(x, y); free = np.ones(N, bool)
    for bx, by, br in block: free &= np.hypot(x - bx, y - by) > br
    dens = fbm(x * .085, y * .085, 3, 200); inside = (np.abs(x + 18) < 16) & (y > -30) & (y < 10)
    wood = ss(-.05, .22, dens + .55 * ss(34, 44, np.abs(x)) + .34 * ss(37, 44, y) - .10 * ss(14, 26, y) * (np.abs(x) < 36) * ss(37, 33, y) - .55 * ((y < 13) & (y > -38.6) & (np.abs(x) < 37)) + .34 * (y < -39) + .5 * ss(25, 34, np.abs(x)) * (y < -36) + .45 * (np.hypot(x - 33.6, y - 16) < 13) * (np.hypot(x - 33.6, y - 16) > 6.5)); wood *= (z < 21.5 + 3 * dens) * (sl < 1.55) * free * (far > 2.7) * (way > .75) * (riv > 3.0) * (lf > 1.18)
    wood *= ~((np.hypot(x - 33.6, y - 14) < 7.2)); wood *= ~((y > 24.5) & (y < 34) & (x > -31) & (x < 30) & (dens < .25)); wood *= ~((y > 39.5) & (y < 51) & (np.abs(x - 7) < 7.5))
    # in front of a line no tree may hide the train
    low = np.zeros(N, bool)
    for (cx0, cx1, ly) in ((-60, 60, -34.2), ): low |= (y < ly) & (y > ly - 4.8) & (x > cx0) & (x < cx1); low |= (y < ly) & (y > ly - 13.5) & (np.abs(x) < 30.5)
    low |= (y > 17) & (y < 28) & (x > -45) & (x < 31) ; low |= (y > 3.6) & (y < 11.5) & (np.abs(x) < 35); low |= (y > 48) & (y < 57) & (x > -40) & (x < -12); low |= (y > 45) & (y < 53) & (x > 14) & (x < 45)
    snowy = season in ("winter",); taken = np.zeros((0, 2)); pick = rs.rand(N); cnt = 0; pts = []
    grid = {}
    def room(px, py, r):
        gx, gy = int(px // 2), int(py // 2)
        for i in range(gx - 1, gx + 2):
            for j in range(gy - 1, gy + 2):
                for q in grid.get((i, j), ()):
                    if (q[0] - px) ** 2 + (q[1] - py) ** 2 < r * r: return False
        grid.setdefault((gx, gy), []).append((px, py)); return True
    for i in np.nonzero(pick < wood * .85)[0]:
        if low[i] and rs.rand() < (.80 if y[i] < -39 else .93): continue
        if not room(x[i], y[i], 1.35): continue
        k = R.uniform(.72, 1.22) * ((.42 if -39 < y[i] < -34 else .60) if low[i] else 1) * (1 - .30 * float(ss(15, 23, z[i]))); s = src[R.randrange(6)]; o = inst(s, col, (x[i], y[i], z[i] - .1), R.random() * 6.28, (k * R.uniform(.9, 1.1), k * R.uniform(.9, 1.1), k * R.uniform(.92, 1.18))); cnt += 1
    # broad-leaved trees by the village, the lake and the lanes
    ok = free & (far > 3.0) & (way > .9) & (riv > 3.4) & (lf > 1.22) & (sl < .6) & (y < 27) & (z < 11) & (np.abs(x) < 42); near = (lf < 1.75) | (way < 2.4) | inside; c2 = 0
    if not snowy or True:
        for i in np.nonzero(ok & near & (pick > .80))[0]:
            if c2 > 105: break
            if low[i] or not room(x[i], y[i], 2.5): continue
            k = R.uniform(.62, 1.0) * (.8 if inside[i] else 1); inst(tr[R.randrange(3)], col, (x[i], y[i], z[i] - .1), R.random() * 6.28, k); c2 += 1
    ok = free & (far > 1.9) & (way > .15) & (riv > 2.2) & (lf > 1.08) & (sl < 1.3) & (z < 19); nb = 0
    for i in np.nonzero(ok & (pick < .17) & ((dens > -.12) | (y < -30)))[0]:
        q = rs.rand()
        if q < .36: inst(bu[R.randrange(3)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.55, 1.15))
        elif q < .52 : inst(ro[R.randrange(4)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.25, .75))
        elif not snowy: inst(tu[R.randrange(3)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.8, 1.5))
        nb += 1
    for i in np.nonzero((lf > 1.03) & (lf < 1.2) & (pick < .30) & (far > 2) & free)[0]: inst(ro[R.randrange(4)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.18, .5))
    for i in np.nonzero((riv > 1.5) & (riv < 3.0) & (pick < .5) & (far > 2.2) & (y > 6) & (y < 47))[0]: inst(ro[R.randrange(4)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.3, .95))
    if season in ("spring", "summer"):
        fd = fbm(x * .22, y * .22, 2, 300); lim = 2400 if season == "spring" else 1700; c3 = 0
        for i in np.nonzero(free & (far > 1.8) & (way > .1) & (riv > 2.5) & (lf > 1.2) & (sl < .8) & (z < 15) & (y < 36) & (fd > -.05) & (pick > .55))[0]:
            if c3 >= lim: break
            inst(fl[int((fbm(np.array([x[i] * .12]), np.array([y[i] * .12]), 2, 400)[0] * 3.2 + 2.5 + rs.rand()) % 5)], col, (x[i], y[i], z[i]), R.random() * 6.28, R.uniform(.9, 1.7)); c3 += 1
    print("firs", cnt, "trees", c2, "low", nb, flush=True)

LIGHTS = []
def lampat(col, x, y, z, power=60, r=.25, c=(1, .60, .27)):
    l = bpy.data.lights.new("lamp", "POINT"); l.energy = 0; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new("lamp", l); o.location = (x, y, z); col.objects.link(o); LIGHTS.append((l, power))

def mark(d):
    for c in ('built', 'snow'):
        for o in bpy.data.collections[c].objects:
            if 'day' not in o: o['day'] = d

def put(b, col, at, rz=0, bevel=.035, name="b"): return b.obj(name, col, bevel, at, rz)

def world_build(season, day):
    t0 = time.time(); reset(); lib(); LIGHTS.clear(); sc = bpy.context.scene
    if season in ("autumn", "late"):
        for nm, a, b_ in (("leaf", (.62, .23, .030), (.72, .40, .045)), ("bush", (.30, .15, .04), (.42, .23, .05))):
            t = MATS[nm].node_tree
            for n in t.nodes:
                if n.type == "RGB": n.outputs[0].default_value = (*a, 1)
                if n.type == "MIX" and n.data_type == "RGBA" and not n.inputs[7].is_linked and abs(n.inputs[7].default_value[0] - .86) > .001: n.inputs[7].default_value = (*b_, 1)
                if n.type == "HUE_SAT" and nm == "leaf":
                    for q in t.nodes:
                        if q.type == "MATH" and q.operation == "MULTIPLY_ADD" and any(l.to_node == n for l in q.outputs[0].links): q.inputs[1].default_value = .075; q.inputs[2].default_value = .462
    if season in ("winter", "thaw"):
        for nm, a, b_ in (("leaf", (.17, .105, .06), (.25, .16, .09)), ("bush", (.13, .10, .05), (.20, .15, .07))):
            for n in MATS[nm].node_tree.nodes:
                if n.type == "RGB": n.outputs[0].default_value = (*a, 1)
                if n.type == "MIX" and n.data_type == "RGBA" and not n.inputs[7].is_linked and abs(n.inputs[7].default_value[0] - .86) > .001: n.inputs[7].default_value = (*b_, 1)
    geo.PADS[:] = [(-17.4, -17.4, 4.6), CHURCH]; geo._line_pts.clear()
    geo.pads_from(HOUSES); geo.pads_from([v for k, v in SPECIAL.items() if k not in ("hotel",)]); geo.settle(); g = geo.ground
    base, live, snowc = collection("base"), collection("built"), collection("snow"); land = terrain(base, season); water(base, season)
    track(base, geo.LAKESIDE, 0, geo.LAKESIDE.len, "lakeside"); snowy = season in ("winter", "late")
    def add(pair, at, rz=0, bevel=.035, name="b"):
        put(pair[0], live, at, rz, bevel, name)
        if snowy and pair[1].v: put(pair[1], snowc, at, rz, .10, name + "_snow")
    # the bridge of the lakeside line over the river
    d0 = min(range(int(geo.LAKESIDE.len)), key=lambda d: np.hypot(*(geo.LAKESIDE.at(d)[:2] - np.array((8.2, 11))))); put(B.viaduct(geo.LAKESIDE, d0 - 4.2, d0 + 4.2, lambda x, y: -.6, 2), live, (0, 0, 0), 0, .03, "bridge")
    R = random.Random(5); V = []
    spec = [dict(w=5.6, d=5.6, shut="shutter"), dict(w=5.2, d=5.8, shut="shutterred", lower="plaster", upper="wood", roofm="roofred"), dict(w=6.0, d=5.6, shut="shutter", upper="wood"), dict(w=5.0, d=5.2, shut="shutterred", lower="stonepale", upper="woodwarm"), dict(w=4.9, d=5.4, floors=1, shut="shutter", upper="woodwarm", roofm="roof"), dict(w=5.4, d=5.6, shut="shutter", lower="plaster2", upper="wood", flowers="flowerpink", roofm="roofred")]
    chim = []
    for i, k in enumerate(spec): V.append(B.chalet(random.Random(20 + i), **k))
    for x, y, r, k, rz, d in HOUSES:
        if d > day: continue
        z = geo.PADZ[(x, y)]; b, s, c = V[k]; add((b, s), (x, y, z), rz, .035, "house%d" % k); chim.append((x + c[0] * math.cos(rz) - c[1] * math.sin(rz), y + c[0] * math.sin(rz) + c[1] * math.cos(rz), z + c[2])); lampat(live, x + .4, y - 3.7, z + 1.9, 26); mark(d)
    mark(0); z = geo.PADZ[CHURCH[:2]]; add(B.church(), (CHURCH[0], CHURCH[1] + 1.2, z), .04, .03, "church"); lampat(live, CHURCH[0], CHURCH[1] - 6.6, z + 2.4, 60)
    for q in (-2.0, 2.0): lampat(live, CHURCH[0] + q * 1.2, CHURCH[1] - 5.4, z + .8, 60)
    x, y, _ = SPECIAL["stationA"]; add(B.station(True), (x, y, 1.32), 0, .03, "station")
    for q in (-7, -3.2, 3.2, 7): lampat(live, x + q, y - 2.6, 3.7, 46)
    b = MB()
    posts = [(-14.2, -20.6), (-20.8, -20.0), (-20.6, -14.2), (-14.0, -14.2), (-18.8, -25.0), (-1, -28.7), (8, -30.6), (18, -29.0), (27, -22.6), (31.2, -12.0), (28.4, -2), (-17.8, 2.6), (-15.0, 10.6), (-26.0, -15.4), (-5.6, -16.4), (-6.2, .6)]
    for px, py in posts: B.lamppost(b, px, py, g(px, py)); lampat(live, px, py - .1, g(px, py) + 2.75, 46)
    # a jetty with boats, benches, a fence, a pasture
    for i in range(12): b.box(-2.2 + i * .62, -19.2 + .12 * i, .42, .54, 1.5, .10, "woodpale");
    for i in range(0, 12, 3):
        for s in (-1, 1): b.tube((-2.2 + i * .62, -19.2 + .12 * i + s * .74, -1.5), (-2.2 + i * .62, -19.2 + .12 * i + s * .74, .95), .09, .09, "wood", 7)
    for i, (px, py) in enumerate([(4.6, -28.0), (12, -28.4), (20, -26.4), (29.0, -14.6)]): b.push(px, py, g(px, py), [.0, .0, .35, 1.4][i]); b.box(0, 0, .42, 1.5, .42, .08, "woodpale"); b.box(0, -.2, .74, 1.5, .07, .4, "woodpale"); b.box(-.55, 0, .2, .08, .4, .4, "iron"); b.box(.55, 0, .2, .08, .4, .4, "iron"); b.pop()
    fence = [[(-37.6, -31), (-41, -26), (-42, -18)], [(-7, 15.4), (-14, 15.8), (-26, 16.2)], [(-6, -38.0), (-14, -41.6), (-20, -42)], [(9, -38.6), (12, -43)], [(16.5, 12.4), (24, 9.2), (28.5, 6.6)]]
    for f in fence:
        C = geo.catmull(f, step=.4); acc = 0
        for i in range(0, len(C) - 4, 4): p, q = C[i], C[i + 4]; zp, zq = g(*p), g(*q); b.box(p[0], p[1], zp + .38, .13, .13, 1.0, "woodpale"); [b.tube((p[0], p[1], zp + h), (q[0], q[1], zq + h), .045, .045, "woodpale", 5) for h in (.42, .74)]
    put(b, live, (0, 0, 0), 0, 0, "furniture"); put(B.fountain(), live, (-17.4, -17.4, geo.PADZ[(-17.4, -17.4)]), 0, .02, "fountain")
    for k, (bx, by, rz) in (("row", (.4, -17.4, .3)), ("row", (4.9, -20.2, -.15)), ("row", (27.0, -19.6, 1.2))): put(B.boat(k), live, (bx, by, .02), rz, 0, "boat")
    b = MB(); b.box(0, 0, 1.0, 3.4, 2.8, 2.6, "woodwarm"); b.box(-1.5, 0, .2, .3, 2.6, 2, "wood"); s = MB(); b.push(rz=math.pi / 2); B.gable(b, 2.8, 3.4, 2.3, 1.1, .4, .12, "roofred", "woodwarm"); b.pop(); s.push(rz=math.pi / 2); B.gable(MB(), 2.8, 3.4, 2.3, 1.1, .4, .12, "roofred", "woodwarm", snow=s); s.pop(); b.box(-1.74, 0, 1.0, .06, 1.5, 1.7, "dark"); x, y, _ = SPECIAL["boathouse"]; add((b, s), (x, y, geo.PADZ[(x, y)]), .35, .02, "boathouse")
    # castle: a ruin, then restored
    mark(0); z = 13.2; add(B.castle(day < 60), (33.6, 16.0, z), -.12, .03, "castle")
    if day >= 60:
        for q in ((-1, -5.6, .8), (-5, -5, -1.5), (5.2, -5.2, -1.4), (.9, -1.6, 4.4), (-2.2, .2, 5)): lampat(live, 33.6 + q[0], 16 + q[1], z + q[2] + .4, 95, .4)
    mark(60 if day >= 60 else 0)
    if day >= 7:   # the market corner: stalls, more lamps, garden beds
        b = MB()
        for i, (px, py, rz) in enumerate(((-20.4, -17.2, 1.4), (-14.4, -17.0, -1.4), (-18.9, -14.2, .3))):
            b.push(px, py, geo.PADZ[(-17.4, -17.4)], rz); [b.box(sx * .85, sy * .5, .9, .08, .08, 1.8, "woodpale") for sx in (-1, 1) for sy in (-1, 1)]; b.box(0, 0, .7, 1.8, 1.0, .12, "woodpale"); b.box(0, 0, .35, 1.7, .9, .6, "woodwarm")
            for k in range(6): b.add([(-1 + k / 3, -.75, 1.75), (-1 + (k + 1) / 3, -.75, 1.75), (-1 + (k + 1) / 3, 0, 2.25), (-1 + k / 3, 0, 2.25), (-1 + (k + 1) / 3, .75, 1.75), (-1 + k / 3, .75, 1.75)], [(0, 1, 2, 3), (3, 2, 4, 5)], ("cloth", "cloth2")[k % 2] if i != 1 else ("clothgreen", "cloth2")[k % 2])
            for k in range(8): b.ball(-.75 + k * .21, -.2 + .2 * (k % 2), .86, .13, ["flowerred", "floweryellow", "leaf"][k % 3], 6)
            b.pop(); lampat(live, px, py - .4, geo.PADZ[(-17.4, -17.4)] + 1.6, 30, .1)
        put(b, live, (0, 0, 0), 0, .015, "market")
    mark(7)
    if day >= 15:   # a farm with a water wheel, hay, a lookout pavilion by the lake
        x, y, _ = SPECIAL["farm"]; z = geo.PADZ[(x, y)]; add((V[4][0], V[4][1]), (x, y, z), -.35, .035, "farm"); chim.append((x + .5, y + .5, z + 4.2)); lampat(live, x, y - 3.5, z + 1.6, 30); b = MB()
        b.push(13.6, 15.2, 1.2, .15); b.box(0, 0, 1.4, 2.6, 2.6, 3.6, "stone"); b.push(rz=0); B.gable(b, 2.8, 2.8, 3.2, 1.3, .35, .13, "roof", "woodwarm"); b.pop();
        for i in range(12): a = i * math.pi / 6; b.push(-1.62, 0, .8, 0, a); b.box(0, 1.15, 0, .5, .5, .07, "wood"); b.box(0, .6, 0, .1, 1.2, .08, "wood"); b.pop()
        b.push(-1.62, 0, .8, 0, 0, math.pi / 2); b.lathe([(1.32, -.28), (1.32, -.2), (1.2, -.2), (1.2, -.28), (1.32, -.28)], "wood", 24); b.lathe([(1.32, .28), (1.32, .2), (1.2, .2), (1.2, .28), (1.32, .28)], "wood", 24); b.pop(); b.box(0, -1.32, 1.8, .6, .08, .7, "glass"); b.pop()
        px, py = 17.5, -29.6 + 1.9; z = g(px, py); b.lathe([(1.5, z - .5), (1.5, z + .3), (0, z + .3)], "stonepale", 8, px, py)
        for i in range(8): a = i * math.pi / 4 + .39; b.tube((px + 1.25 * math.cos(a), py + 1.25 * math.sin(a), z + .3), (px + 1.25 * math.cos(a), py + 1.25 * math.sin(a), z + 2.2), .06, .06, "trim", 6)
        b.lathe([(1.7, z + 2.15), (1.0, z + 2.75), (.12, z + 3.3), (.1, z + 3.6), (0, z + 3.7)], "copper", 8, px, py); lampat(live, px, py, z + 1.9, 24, .1); R2 = random.Random(9)
        for i in range(7): px, py = -33 + R2.uniform(-5, 7), 24 + R2.uniform(-2.5, 2.5); z = g(px, py); b.lathe([(.72, z - .2), (.78, z + .5), (.5, z + 1.15), (.05, z + 1.5)], "hay", 10, px, py)
        for i in range(9):   # beds of flowers round the square
            a = i * .7; px, py = -17.4 + 5.0 * math.cos(a), -17.4 + 4.7 * math.sin(a)
            if min(geo._near("path%d" % q, None, np.array([px]), np.array([py]))[0][0] for q in range(4)) > 1.5: z = g(px, py); [b.ball(px + R2.uniform(-.7, .7), py + R2.uniform(-.4, .4), z + .14, .15, ["flowerred", "flowerwhite", "flowerpink", "bush"][k % 4], 6) for k in range(12)]
        put(b, live, (0, 0, 0), 0, .015, "farmyard")
    mark(15); L = geo.UPPER
    if day >= 30:
        track(live, L, geo.UP_IN - 1.5, geo.UP_OUT + 1.5, "upper"); a = min(np.arange(20, 80, .25), key=lambda d: abs(L.at(d)[0] + 7.6)); e = min(np.arange(20, 90, .25), key=lambda d: abs(L.at(d)[0] - 23.4)); put(B.viaduct(L, a, e, g, 6), live, (0, 0, 0), 0, .03, "viaduct")
        for d, flip in ((geo.UP_IN, math.pi), (geo.UP_OUT, 0)):
            p, q = L.at(d), L.at(d + .5) - L.at(d - .5); put(B.portal(), live, (p[0], p[1], p[2] - .30), math.atan2(q[1], q[0]) + flip, .03, "portal"); lampat(live, p[0] + (.9 if flip else -.9), p[1] - 1.8, p[2] + 3.0, 30, .1)
        x, y, _ = SPECIAL["halt"]; add(B.station(False), (x, y, Z2S := geo.Z2 - .03), 0, .03, "halt"); [lampat(live, x + q, y - 2.8, geo.Z2 + 2.4, 40) for q in (-4, 0, 4)]; b = MB(); [B.lamppost(b, x + q, y - 1.75, geo.Z2 + .3, 2.2) for q in (-4, 4)]; put(b, live, (0, 0, 0), 0, 0, "haltlamps")
    mark(30)
    if day >= 45:
        b = MB()
        for d in (geo.UP_IN + 6, geo.UP_OUT - 5): p = L.at(d); b.tube((p[0], p[1] + 1.9, p[2] - .3), (p[0], p[1] + 1.9, p[2] + 3.0), .07, .06, "iron", 7); b.box(p[0], p[1] + 1.8, p[2] + 2.9, .4, .2, .8, "iron"); b.ball(p[0], p[1] + 1.66, p[2] + 3.08, .13, "signal", 8)
        put(b, live, (0, 0, 0), 0, 0, "signals")
    mark(45)
    if day >= 90:
        K = geo.RACK; track(live, K, geo.RACK_IN - 1.5, K.len, "rack"); p, q = K.at(geo.RACK_IN), K.at(geo.RACK_IN + .5) - K.at(geo.RACK_IN - .5); put(B.portal(), live, (p[0], p[1], p[2] - .30), math.atan2(q[1], q[0]) + math.pi, .03, "portal3")
        x, y, _ = SPECIAL["summit"]; add(B.station(False), (x, y, 24.45), 0, .03, "summit"); b = MB(); b.lathe([(1.5, 23), (1.5, 27.4), (1.7, 27.6), (0, 27.6)], "stonepale", 16, x + 5.2, y + .6); b.lathe([(1.62, 27.5), (1.3, 28.6), (.7, 29.3), (0, 29.55)], "copper", 16, x + 5.2, y + .6); [b.box(x + 5.2 + 1.5 * math.cos(a), y + .6 + 1.5 * math.sin(a), 26.4, .3, .3, .8, "glass") for a in (-2.2, -1.57, -.9)]
        [B.lamppost(b, x + q, y - 2.0, 24.4, 2.0) for q in (-3.4, 3.4)]; b.box(x - 4.6, y - 1, 26, .08, .08, 4, "woodpale"); b.box(x - 4.1, y - 1, 27.5, 1.0, .04, .6, "cloth"); put(b, live, (0, 0, 0), 0, .015, "observatory"); [lampat(live, x + q, y - 2.9, 26.8, 60) for q in (-3, 1, 4)]
    mark(90)
    if day >= 120:
        x, y, _ = SPECIAL["depot"]; track(live, geo.DEPOT, 0, geo.DEPOT.len, "depotline"); add(B.depot(), (x - 4.0, y - .9, 1.35), -.30, .03, "depot"); b = B.watertower(); put(b, live, (14.0, -46.4, g(14.0, -46.4)), 0, .02, "tower"); lampat(live, x + 3.2, y - 2.4, 4.0, 60); lampat(live, x + 3.2, y + 2.4, 4.0, 60); b = MB()
        for i in range(26): a = random.Random(i); b.ball(10.5 + a.gauss(0, .7), -43.6 + a.gauss(0, .5), 1.2 + a.uniform(0, .45), .3, "iron", 6, rnd=.3, seed=i)
        put(b, live, (0, 0, 0), 0, 0, "coal")
    mark(120)
    if day >= 180:
        track(live, geo.YARD, 0, geo.YARD.len, "yard"); x, y, _ = SPECIAL["mill"]; z = geo.PADZ[(x, y)]; b, s = MB(), MB(); b.box(0, 0, 1.4, 8.4, 4.0, 3.4, "woodwarm"); b.box(0, 0, -.3, 8.6, 4.2, 1.6, "stone"); b.push(rz=math.pi / 2); B.gable(b, 4.0, 8.4, 3.1, 1.3, .6, .15, "roof", "wood"); b.pop(); b.box(-1.4, 2.03, 1.35, 3.2, .08, 2.5, "dark"); [windows(b, q, 2.0, 1.8, .7, .8, "back") for q in (1.6, 3)] if hasattr(B, "none") else None
        [B.windows(b, q, -2.0, 1.8, .8, .9) for q in (-3, -1, 1, 3)]; put(b, live, (x, y, z), .06, .03, "mill"); b = MB(); R2 = random.Random(3)
        for sx, n in ((-19.4, 5), (-16.0, 4), (-36.2, 4)):
            for r_ in range(n):
                for k in range(n - r_): yy = -42.0 - (k + r_ * .5) * .56; b.tube((sx - 1.5, yy, 1.45 + r_ * .48), (sx + 1.5 + R2.uniform(-.1, .1), yy, 1.45 + r_ * .48), .27, .25, "woodpale" if (k + r_) % 3 else "bark", 9)
        b.box(-8.4, -41.6, 1.9, .3, .3, 2.6, "iron"); b.tube((-8.4, -41.6, 3.1), (-10.6, -40.6, 3.9), .13, .1, "iron", 7); b.tube((-10.6, -40.6, 3.9), (-10.6, -40.6, 2.6), .03, .03, "iron", 5); [b.box(-5.6 + i * 1.0, -40.7, 1.6, .8, .7, .7, "woodpale") for i in range(3)]; put(b, live, (0, 0, 0), 0, .015, "goods"); lampat(live, x + 6, y + 3, 4, 60); lampat(live, x - 3, y + 3, 4, 60)
        track(live, geo.UPPER, geo.UP_IN + 6, geo.UP_IN + 7, "x") if False else None
    mark(180)
    if day >= 270:
        track(live, geo.HIDDEN, geo.HID_IN - 1.5, geo.HID_OUT + 1.5, "hidden")
        for d, flip in ((geo.HID_IN, math.pi),): p, q = geo.HIDDEN.at(d), geo.HIDDEN.at(d + .5) - geo.HIDDEN.at(d - .5); put(B.portal(), live, (p[0], p[1], p[2] - .30), math.atan2(q[1], q[0]) + flip, .03, "portalh")
        x, y, _ = SPECIAL["hidst"]; add(B.station(False), (x, y, 14.55), 0, .03, "hidstation")
        for k, nm in ((3, "hid1"), (0, "hid2"), (4, "hid3")): x, y, _ = SPECIAL[nm]; add((V[k][0], V[k][1]), (x, y, geo.PADZ[(x, y)]), -.1, .03, nm); lampat(live, x, y - 3.4, geo.PADZ[(x, y)] + 1.8, 60)
        lampat(live, 28.6, 52.4, 17, 90)
    mark(270)
    if day >= 365:   # a cable railway through the air to the summit, a lake steamer pier, a grand hotel by the shore
        b = MB(); A, E = Vector((-37.5, 21, g(-37.5, 21) + 3.4)), Vector((-28.4, 59.4, 28.0));
        for s in (-.5, .5): pr = None; [b.tube(tuple(A.lerp(E, i / 16) + Vector((s, 0, -3.2 * math.sin(math.pi * i / 16)))), tuple(A.lerp(E, (i + 1) / 16) + Vector((s, 0, -3.2 * math.sin(math.pi * (i + 1) / 16)))), .035, .035, "iron", 5) for i in range(16)]
        for u, s in ((.16, -.5), (.55, .5)): p = A.lerp(E, u) + Vector((s, 0, -3.2 * math.sin(math.pi * u))); b.box(p.x, p.y, p.z - .5, .06, .06, 1.0, "iron"); b.box(p.x, p.y, p.z - 1.5, 1.1, 1.5, 1.15, "cloth"); b.box(p.x, p.y, p.z - 1.35, 1.14, 1.3, .5, "glass"); b.box(p.x, p.y, p.z - .88, 1.2, 1.6, .12, "trim")
        b.box(A.x, A.y - 1, A.z - 2, 2.8, 3.4, 4.6, "woodwarm"); b.push(A.x, A.y - 1); B.gable(b, 2.8, 3.4, A.z + .3, 1.2, .5, .14, "roofred", "woodwarm"); b.pop(); b.box(A.x, A.y - 2.75, A.z - .9, 1.4, .1, 1.0, "glass"); b.box(E.x, E.y + .4, 26.6, 2.4, 2.6, 4.4, "woodwarm"); b.push(E.x, E.y + .4); B.gable(b, 2.4, 2.6, 28.8, 1.0, .4, .14, "roofred", "woodwarm"); b.pop(); put(b, live, (0, 0, 0), 0, .015, "cable")
    mark(365); block = [(x, y, r + .6) for x, y, r, *_ in HOUSES] + [(CHURCH[0], CHURCH[1], 7.4), (-17.4, -17.4, 5.2)] + [(v[0], v[1], v[2] + 1.0) for k, v in SPECIAL.items() if v[2]] + [(-13.6, -29, 9.5), (-20, -42, 5), (-34, -42.5, 5), (-10, -41, 4), (17, -44, 5.5), (28, -43.5, 7.5), (14, -46.4, 2.5), (13.6, 15.2, 3.0), (-37.5, 20, 3.6), (-28.4, 60, 3), (-17.2, 60.6, 2.8), (17.5, -27.7, 2.4), (-22, 33, 6.5), (-22, 58, 7), (28.6, 55, 5), (30, 52, 8)] + [(px, py, 1.1) for px, py in posts]
    scatter(collection("plants"), season, day, block)
    for v in SNOW: v.outputs[0].default_value = SEASONS[season][0]
    if season in ('late', 'thaw'):   # a roof is white or bare, never speckled
        for nm in ('roof', 'roofred', 'slate', 'copper'):
            for n in MATS[nm].node_tree.nodes:
                if n.type == 'VALUE': n.outputs[0].default_value = 0
    for me in bpy.data.meshes: me.use_fake_user = False
    camera(); print("built", season, day, round(time.time() - t0, 1), "s", len(bpy.data.objects), flush=True)
    return dict(chimneys=[project(c)[:2] for c in chim])

CAM = dict(target=Vector((0, 20.0, 9.6)), pitch=math.radians(29), dist=260, wide=94)
def camera():
    sc = bpy.context.scene; c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); sc.collection.objects.link(o); p = CAM["pitch"]; o.location = CAM["target"] + Vector((0, -math.cos(p), math.sin(p))) * CAM["dist"]; o.rotation_euler = (math.pi / 2 - p, 0, 0)
    c.sensor_fit = "HORIZONTAL"; c.angle = 2 * math.atan(CAM["wide"] / 2 / CAM["dist"]); c.clip_end = 900; c.clip_start = 10; sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = W, H
    r = sc.render; r.engine = "CYCLES"; r.film_transparent = True; r.use_persistent_data = True; r.resolution_percentage = 100; cy = sc.cycles; cy.device = "CPU"; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
    im = r.image_settings
    try: im.media_type = "IMAGE"
    except Exception: pass
    im.file_format = "OPEN_EXR"; im.color_mode = "RGBA"; im.color_depth = "16"; im.exr_codec = "ZIP"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; L = t.links.new; bg = next(n for n in t.nodes if n.type == "BACKGROUND"); tc = t.nodes.new("ShaderNodeTexCoord"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0]); rp = t.nodes.new("ShaderNodeValToRGB"); L(sx.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.42, .42, .42, 1); e[1].position = 1; e[1].color = (.88, .88, .88, 1); q = e.new(.03); q.color = (1, 1, 1, 1); q = e.new(.4); q.color = (.80, .80, .80, 1); L(rp.outputs[0], bg.inputs["Color"]); bg.name = "BG"
    for n, (d, k) in SUNS.items():
        l = bpy.data.lights.new("sun" + n, "SUN"); l.energy = 0; l.angle = math.radians(k); o = bpy.data.objects.new("sun" + n, l); o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)

SUNS = {"E": ((1.0, -.42, .34), 2.2), "N": ((.42, -.72, .92), 1.6), "W": ((-1.0, -.30, .36), 2.4)}   # where the light comes from
def light(part):
    sc = bpy.context.scene; sc.world.node_tree.nodes["BG"].inputs["Strength"].default_value = 1.0 if part == "S" else 0
    for n in SUNS: bpy.data.lights["sun" + n].energy = 4.2 if part == n else 0
    on = part == "L"
    for l, p in LIGHTS: l.energy = p if on else 0
    for v, k in LAMP + HEAD: v.outputs[0].default_value = k if on else 0
    sc.cycles.use_light_tree = on

def depth_mat():
    m = bpy.data.materials.get("depth")
    if m: return m
    m = bpy.data.materials.new("depth"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission"); c = t.nodes.new("ShaderNodeCameraData"); r = t.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = 195; r.inputs[2].default_value = 335; t.links.new(c.outputs["View Z Depth"], r.inputs[0]); i = t.nodes.new("ShaderNodeObjectInfo"); k = t.nodes.new("ShaderNodeCombineColor"); t.links.new(r.outputs[0], k.inputs[0]); t.links.new(i.outputs["Object Index"], k.inputs[1]); t.links.new(k.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m

def fresh(prev, day):
    """the parts of the picture that change between two ages, as boxes"""
    bpy.context.view_layer.update(); R = []
    for c in ('built', 'snow'):
        for o in bpy.data.collections[c].objects:
            if not (prev < o['day'] <= day): continue
            P = [project(o.matrix_world @ Vector(v))[:2] for v in o.bound_box]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); h = min(y1 - y0, 110)
            R.append([max(0, int(x0 - 24 - 1.5 * h)), max(0, int(y0 - 24)), min(W, int(x1 + 24 + 1.5 * h)), min(H, int(y1 + 30))])
    area = lambda r: max(0, r[2] - r[0]) * max(0, r[3] - r[1]); R = [r for r in R if area(r) > 0]; go = True
    while go:
        go = False
        for i in range(len(R)):
            for j in range(i + 1, len(R)):
                u = [min(R[i][0], R[j][0]), min(R[i][1], R[j][1]), max(R[i][2], R[j][2]), max(R[i][3], R[j][3])]
                if area(u) < 1.12 * (area(R[i]) + area(R[j])): R[i] = u; del R[j]; go = True; break
            if go: break
    return R

def shoot(path, part, spp=64, scale=1.0, box=None):
    """box: x0, y0, x1, y1 in pixels from the top left. The result then holds only that part"""
    sc = bpy.context.scene; r = sc.render; light(part); sc.cycles.samples = spp if part != 'D' else 12; bpy.context.view_layer.material_override = depth_mat() if part == 'D' else None; sc.cycles.use_denoising = part != 'D'; r.resolution_percentage = int(scale * 100)
    r.use_border = box is not None; r.use_crop_to_border = box is not None
    if box: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / W, box[2] / W, 1 - box[3] / H, 1 - box[1] / H
    r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t

def project(p):
    c = CAM; a = c["pitch"]; d = Vector(p) - c["target"]; f = Vector((0, math.cos(a), -math.sin(a))); u = Vector((0, math.sin(a), math.cos(a))); z = c["dist"] + d.dot(f); k = c["dist"] / z * W / c["wide"]; return W / 2 + d.x * k, H / 2 - d.dot(u) * k, z

if __name__ == "__main__":
    season, day, out, scale, spp, parts = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    META = world_build(season, day)
    import json; json.dump(META, open(out + '.json', 'w'))
    for q in parts: print(q, round(shoot("%s_%s.exr" % (out, q), q, spp, scale), 1), "s", flush=True)
