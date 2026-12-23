# Cuts the trains and the living things out of the finished valley: with their light, their shadow and what stands before them
import sys, os, json, time, warnings, numpy as np, cv2
import look, geo, scene as S, trains as T, life as Lf
from kit import *
DAY = {"loop": 365}; SPP = dict(S=9, N=7, E=7, W=7, L=9, D=8)
LOOP = [30.0, 46.0, 62.0, 78.0, 96.0, 118.0, 136.0, 156.0, 176.0, 196.0]   # where the front of the train stands, by distance
UP = [41.0, 55.0, 69.0, 83.0]; RK = [24.0, 38.0]; HD = [38.0]
UPT = ["glacier", "mail", "arrow", "timber", "copper", "snow", "christmas", "golden"]
if __name__ == "__main__":
    os.makedirs("cuts", exist_ok=True); bpyscene = S.world_build("winter", 365); st = T.stock(collection("trains")); cast = Lf.cast(); c = collection("life"); acts = {}
    for v in st.values():
        for o, *_ in v: o.pass_index = 1
    for n, (b, at, rz, k) in cast.items(): o = b.obj("life_" + n, c, .0 if n in ("xtree", "castlelights") else .012, at, rz); o.scale = (k, k, k); o.hide_render = True; o.pass_index = 1; acts[n] = o
    # each lamp of a train that throws light: 1 spot on the front
    import bpy; hl = bpy.data.lights.new("head", "SPOT"); hl.color = (1, .80, .48); hl.spot_size = 1.05; hl.spot_blend = .9; hl.shadow_soft_size = .2; hl.energy = 0; ho = bpy.data.objects.new("head", hl); c.objects.link(ho); S.LIGHTS.append((hl, 900))
    bpy.context.scene.cycles.max_bounces = 3; bpy.context.scene.cycles.diffuse_bounces = 2; jobs = []
    for i, d in enumerate(LOOP): jobs += [("loop", geo.LAKESIDE, i, d, [t for t in st if t != "rack"])]
    jobs += [("up", geo.UPPER, i, d, UPT) for i, d in enumerate(UP)] + [("rack", geo.RACK, i, d, ["rack"]) for i, d in enumerate(RK)] + [("hid", geo.HIDDEN, 0, HD[0], ["copper"])]
    def box(objs):
        bpy.context.view_layer.update(); P = [S.project(o.matrix_world @ S.Vector(v))[:2] for o in objs for v in o.bound_box]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); return [max(0, int(x0) - 34), max(0, int(y0) - 16), min(S.W, int(x1) + 34), min(S.H, int(y1) + 16)]
    def shots(r): 
        out = {}
        for q in "SNEWLD": S.shoot("cuts/tmp.exr", q, SPP[q], 1, r); out[q] = look.exr("cuts/tmp.exr").astype(np.float16)
        return out
    def head(line, d):
        p = line.at(d + .3); q = line.at(d + 1.3) - line.at(d); ho.location = (p[0], p[1], p[2] + 1.9); v = S.Vector((q[0], q[1], -.22)); ho.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    t0 = time.time()
    if len(sys.argv) > 1: early = sys.argv[1].split(','); jobs = [(k, l, i, d, [n for n in nn if n in early]) for k, l, i, d, nn in jobs if k in ('loop', 'up')]
    for kind, line, i, d, names in jobs:
        todo = [n for n in names if not os.path.exists("cuts/%s-%d-%s.npz" % (kind, i, n))]
        if not todo: continue
        R = {}; big = None
        for n in todo: T.place(line, d, st[n]); R[n] = box([o for o, *_ in st[n]]); T.hide(st[n]); big = R[n] if big is None else [min(big[0], R[n][0]), min(big[1], R[n][1]), max(big[2], R[n][2]), max(big[3], R[n][3])]
        hl.energy = 0; S.LIGHTS[-1] = (hl, 0); base = shots(big)
        for n in todo:
            T.place(line, d, st[n]); head(line, d); S.LIGHTS[-1] = (hl, 700); r = R[n]; a = shots(r); T.hide(st[n]); y, x = r[1] - big[1], r[0] - big[0]; h, w = a["S"].shape[:2]
            np.savez("cuts/%s-%d-%s.npz" % (kind, i, n), box=np.array(r), **{"a" + q: v for q, v in a.items()}, **{"b" + q: v[y:y + h, x:x + w] for q, v in base.items()}); print(kind, i, n, r, round(time.time() - t0), flush=True)
    if len(sys.argv) > 1: print('FIRST DONE', flush=True)
    S.LIGHTS[-1] = (hl, 0)
    for n, o in acts.items():
        if os.path.exists("cuts/life-0-%s.npz" % n): continue
        o.hide_render = False; r = box([o]); o.hide_render = True; base = shots(r); o.hide_render = False; a = shots(r); o.hide_render = True; np.savez("cuts/life-0-%s.npz" % n, box=np.array(r), **{"a" + q: v for q, v in a.items()}, **{"b" + q: v for q, v in base.items()}); print("life", n, r, round(time.time() - t0), flush=True)
    print("ALL DONE", flush=True)
