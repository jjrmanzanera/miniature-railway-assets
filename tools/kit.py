# Materials and mesh tools. Every material shares one light model, one snow rule and one lamp switch
import bpy, math, random
import numpy as np
from mathutils import Matrix, Vector

SNOW, LAMP, HEAD = [], [], []     # value nodes that the season and the light set
MATS = {}

def _n(t, kind, **kw):
    n = t.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n

def mat(name, col, rough=.75, metal=0., bump=0., scale=8., snow=.0, kind="noise", col2=None, mix=.5, vary=0., emit=None, spec=.35, attr=None, coat=0., sss=0., tip=None):
    """snow: how willingly it holds snow on what faces up. vary: change of tone from object to object"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
    out = _n(t, "ShaderNodeOutputMaterial"); p = _n(t, "ShaderNodeBsdfPrincipled"); L(p.outputs[0], out.inputs[0])
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; p.inputs["Specular IOR Level"].default_value = spec; p.inputs["Coat Weight"].default_value = coat
    geo = _n(t, "ShaderNodeNewGeometry"); tc = _n(t, "ShaderNodeTexCoord")
    rgb = _n(t, "ShaderNodeRGB"); rgb.outputs[0].default_value = (*col, 1); c = rgb.outputs[0]
    if attr:
        a = _n(t, "ShaderNodeAttribute", attribute_name=attr); c = a.outputs["Color"]
    if tip:   # paler at the end of the twigs
        a = _n(t, "ShaderNodeAttribute", attribute_name="tip"); mx = _n(t, "ShaderNodeMix", data_type="RGBA"); L(a.outputs["Fac"], mx.inputs[0]); L(c, mx.inputs[6]); mx.inputs[7].default_value = (*tip, 1); c = mx.outputs[2]
    tex = None
    if kind == "noise" and (bump or col2):
        tex = _n(t, "ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], tex.inputs["Vector"]); h = tex.outputs[0]
    elif kind == "planks":
        tex = _n(t, "ShaderNodeTexWave", bands_direction="Z"); tex.inputs["Scale"].default_value = scale; tex.inputs["Distortion"].default_value = .8; tex.inputs["Detail"].default_value = 1; L(tc.outputs["Object"], tex.inputs["Vector"]); h = tex.outputs["Fac"]
    elif kind in ("brick", "tiles"):
        mp = _n(t, "ShaderNodeMapping"); L(tc.outputs["UV"], mp.inputs[0]); tex = _n(t, "ShaderNodeTexBrick"); L(mp.outputs[0], tex.inputs["Vector"]); tex.inputs["Scale"].default_value = scale; tex.inputs["Mortar Size"].default_value = .025 if kind == "brick" else .035; tex.inputs["Mortar Smooth"].default_value = .5
        tex.inputs["Color1"].default_value = (1, 1, 1, 1); tex.inputs["Color2"].default_value = (.72, .72, .72, 1); tex.inputs["Mortar"].default_value = (.35, .35, .35, 1); h = tex.outputs["Color"]
        mu = _n(t, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); mu.inputs[0].default_value = .75; L(c, mu.inputs[6]); L(h, mu.inputs[7]); c = mu.outputs[2]
    if col2 and tex:
        r = _n(t, "ShaderNodeMapRange"); L(h, r.inputs[0]); r.inputs[1].default_value = .5 - mix * .35; r.inputs[2].default_value = .5 + mix * .35
        mx = _n(t, "ShaderNodeMix", data_type="RGBA"); L(r.outputs[0], mx.inputs[0]); L(c, mx.inputs[6]); mx.inputs[7].default_value = (*col2, 1); c = mx.outputs[2]
    if vary:
        oi = _n(t, "ShaderNodeObjectInfo"); hs = _n(t, "ShaderNodeHueSaturation"); mr = _n(t, "ShaderNodeMapRange"); L(oi.outputs["Random"], mr.inputs[0]); mr.inputs[3].default_value = 1 - vary; mr.inputs[4].default_value = 1 + vary * .8; L(mr.outputs[0], hs.inputs["Value"])
        mh = _n(t, "ShaderNodeMath", operation="MULTIPLY_ADD"); L(oi.outputs["Random"], mh.inputs[0]); mh.inputs[1].default_value = vary * .13; mh.inputs[2].default_value = .5 - vary * .065; L(mh.outputs[0], hs.inputs["Hue"]); L(c, hs.inputs["Color"]); c = hs.outputs[0]
    if bump and tex:
        b = _n(t, "ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .12; L(h, b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    if snow:
        sx = _n(t, "ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sx.inputs[0]); nz = _n(t, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3; L(geo.outputs["Position"], nz.inputs["Vector"])
        v = _n(t, "ShaderNodeValue"); v.outputs[0].default_value = 0; SNOW.append(v)
        a1 = _n(t, "ShaderNodeMath", operation="MULTIPLY_ADD"); L(nz.outputs[0], a1.inputs[0]); a1.inputs[1].default_value = .9; L(sx.outputs[2], a1.inputs[2])      # up + .9 noise: about .45 .. 1.45
        a2 = _n(t, "ShaderNodeMath", operation="MULTIPLY_ADD"); L(v.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = snow; L(a1.outputs[0], a2.inputs[2])
        r = _n(t, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L(a2.outputs[0], r.inputs[0]); r.inputs[1].default_value = 1.62; r.inputs[2].default_value = 1.92
        g = _n(t, "ShaderNodeMath", operation="GREATER_THAN"); L(v.outputs[0], g.inputs[0]); g.inputs[1].default_value = .01; q = _n(t, "ShaderNodeMath", operation="MULTIPLY"); L(r.outputs[0], q.inputs[0]); L(g.outputs[0], q.inputs[1])
        mx = _n(t, "ShaderNodeMix", data_type="RGBA"); L(q.outputs[0], mx.inputs[0]); L(c, mx.inputs[6]); mx.inputs[7].default_value = (.86, .89, .94, 1); c = mx.outputs[2]
    L(c, p.inputs["Base Color"])
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.4, .5, .3); p.inputs["Subsurface Scale"].default_value = .3
    if emit:
        k, head = emit[3], len(emit) > 4; v = _n(t, "ShaderNodeValue"); v.outputs[0].default_value = 0; (HEAD if head else LAMP).append((v, k)); p.inputs["Emission Color"].default_value = (*emit[:3], 1)
        if not head:   # some rooms are dark, some dim
            oi = _n(t, "ShaderNodeObjectInfo"); wn = _n(t, "ShaderNodeTexWhiteNoise", noise_dimensions="4D"); at = _n(t, "ShaderNodeAttribute", attribute_name="pane"); L(at.outputs["Vector"], wn.inputs["Vector"]); L(oi.outputs["Random"], wn.inputs["W"])
            r = _n(t, "ShaderNodeMapRange"); L(wn.outputs[0], r.inputs[0]); r.inputs[1].default_value = .12; r.inputs[2].default_value = .55; r.inputs[3].default_value = .08; r.inputs[4].default_value = 1
            q = _n(t, "ShaderNodeMath", operation="MULTIPLY"); L(v.outputs[0], q.inputs[0]); L(r.outputs[0], q.inputs[1]); L(q.outputs[0], p.inputs["Emission Strength"])
        else: L(v.outputs[0], p.inputs["Emission Strength"])
    MATS[name] = m
    return m

def lib():
    W = (1.0, .56, .22)
    mat("wood", (.135, .062, .028), .72, bump=.35, scale=3.4, kind="planks", vary=.25, snow=.35, col2=(.20, .098, .045), mix=.9)
    mat("woodwarm", (.36, .175, .072), .7, bump=.3, scale=3.4, kind="planks", vary=.22, snow=.35, col2=(.27, .12, .048), mix=.9)
    mat("woodpale", (.52, .34, .185), .7, bump=.25, scale=4, kind="planks", vary=.15, snow=.35)
    mat("trim", (.80, .73, .59), .6, snow=.3); mat("plaster", (.80, .72, .575), .85, bump=.12, scale=5, vary=.09, snow=.25, col2=(.70, .61, .47), mix=.9)
    mat("plaster2", (.72, .52, .36), .85, bump=.12, scale=5, vary=.12, snow=.25)
    mat("stone", (.40, .365, .315), .9, bump=.6, scale=2.6, kind="brick", snow=.75, vary=.06); mat("stonepale", (.60, .55, .46), .9, bump=.6, scale=2.4, kind="brick", snow=.8, vary=.05)
    mat("roof", (.155, .083, .055), .8, bump=.7, scale=3.0, kind="tiles", snow=1.1, vary=.22); mat("roofred", (.36, .115, .060), .75, bump=.7, scale=3.0, kind="tiles", snow=1.1, vary=.18)
    mat("slate", (.105, .135, .175), .55, bump=.6, scale=3.4, kind="tiles", snow=1.0, vary=.12); mat("copper", (.20, .42, .35), .55, bump=.2, scale=6, snow=.8, col2=(.30, .28, .20), mix=.5)
    mat("snowpack", (.88, .91, .96), .6, bump=.25, scale=2.2, sss=.15)
    mat("glass", (.055, .075, .09), .12, spec=.7, emit=(*W, 5.2)); mat("glassred", (.45, .10, .06), .3, emit=(1, .30, .10, 3.0))
    mat("lamp", (.95, .82, .6), .4, emit=(1.0, .62, .28, 26.0)); mat("signal", (.9, .5, .1), .4, emit=(1.0, .25, .06, 14.0)); mat("dark", (.012, .011, .010), 1.0, spec=0)
    mat("iron", (.035, .038, .042), .45, .6, snow=.2); mat("steel", (.42, .43, .44), .28, .9); mat("rust", (.16, .085, .055), .7, .2, snow=.5); mat("gold", (.80, .52, .16), .28, 1.0); mat("brass", (.72, .46, .17), .3, 1.0)
    mat("ballast", (.31, .285, .25), .95, bump=1.0, scale=16, col2=(.18, .165, .145), mix=.7, snow=.62); mat("sleeper", (.12, .072, .042), .9, snow=.25)
    mat("rock", (.36, .345, .32), .92, bump=.8, scale=1.4, col2=(.22, .215, .21), mix=1, snow=.9, vary=.15)
    mat("bark", (.13, .082, .052), .9, bump=.4, scale=9, snow=.2)
    mat("fir", (.022, .070, .036), .85, tip=(.085, .195, .072), vary=.30, snow=.82, spec=.15); mat("fir2", (.030, .092, .040), .85, tip=(.13, .245, .075), vary=.30, snow=.80, spec=.15)
    mat("leaf", (.10, .23, .045), .85, bump=.8, scale=5, col2=(.20, .36, .075), mix=.9, vary=.25, snow=.55, spec=.15); mat("bush", (.075, .17, .045), .9, bump=.8, scale=6, col2=(.15, .27, .07), mix=.9, vary=.3, snow=.75, spec=.15)
    mat("flowerred", (.62, .045, .05), .7, vary=.2, snow=.6); mat("flowerwhite", (.86, .84, .76), .7, snow=.6); mat("floweryellow", (.85, .55, .05), .7, vary=.15); mat("flowerblue", (.20, .24, .66), .7, vary=.3); mat("flowerpink", (.74, .24, .38), .7, vary=.3)
    mat("shutter", (.075, .20, .135), .6, vary=.35, snow=.2); mat("shutterred", (.36, .045, .045), .6, snow=.2); mat("cloth", (.42, .035, .055), .8, snow=.4); mat("cloth2", (.80, .72, .55), .8, snow=.4); mat("clothgreen", (.08, .24, .16), .8, snow=.4)
    mat("skin", (.62, .38, .26), .6); mat("hay", (.62, .43, .15), .95, bump=.6, scale=8, snow=.6)
    mat("foam", (.90, .95, .97), .45, bump=.5, scale=3, col2=(.50, .74, .76), mix=1.2)
    mat("twig", (.30, .235, .19), .85, bump=.2, scale=9, snow=.95)
    return MATS

class MB:
    """builds one mesh out of simple solids, with a stack of places"""
    def __init__(s): s.v, s.f, s.m, s.uv, s.sm, s.names, s.M, s.tip, s.pane, s.np = [], [], [], [], [], [], [Matrix()], [], [], 0
    def push(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=1): s.M.append(s.M[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Scale(k, 4)); return s
    def pop(s): s.M.pop()
    def _mi(s, name):
        if name not in s.names: s.names.append(name)
        return s.names.index(name)
    def add(s, vs, fs, name, smooth=False, uvs=None, tip=0):
        b = len(s.v); M = s.M[-1]; mi = s._mi(name); s.np += 1
        W = [M @ Vector(v) for v in vs]; s.v += W; s.tip += (tip if isinstance(tip, list) else [tip] * len(vs)); s.pane += [s.np] * len(vs)
        for f in fs:
            s.f.append([b + i for i in f]); s.m.append(mi); s.sm.append(smooth)
            P = [Vector(vs[i]) for i in f]; n = Vector((0, 0, 0))
            for i in range(1, len(P) - 1): n += (P[i] - P[0]).cross(P[i + 1] - P[0])
            n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
            u = Vector((0, 0, 1)).cross(n) if abs(n.z) < .95 else Vector((1, 0, 0)); u.normalize(); w = n.cross(u)
            s.uv += [(p.dot(u), p.dot(w)) for p in P]
    def box(s, x, y, z, a, b, c, name, base=False):
        """centre x, y; z is the centre, or the foot with base"""
        if base: z += c / 2
        X, Y, Z = a / 2, b / 2, c / 2
        s.add([(x + i * X, y + j * Y, z + k * Z) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], name)
    def prism(s, poly, y0, y1, name, axis="y", smooth=False):
        """a flat outline in x, z pushed along y"""
        n = len(poly); vs = [(p[0], y0, p[1]) for p in poly] + [(p[0], y1, p[1]) for p in poly]
        if axis == "x": vs = [(v[1], v[0], v[2]) for v in vs]
        fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        if axis == "x": fs = [tuple(reversed(f)) for f in fs]
        s.add(vs, fs, name, smooth)
    def tube(s, p0, p1, r0, r1, name, n=14, caps=True, smooth=True, tip=0):
        a, b = Vector(p0), Vector(p1); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); vs = []
        for c, r in ((a, r0), (b, r1)): vs += [c + (u * math.cos(i * 2 * math.pi / n) + w * math.sin(i * 2 * math.pi / n)) * r for i in range(n)]
        s.add(vs, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], name, smooth, tip=tip)
        if caps:
            if r0 > .001: s.add(vs[:n], [tuple(reversed(range(n)))], name)
            if r1 > .001: s.add(vs[n:], [tuple(range(n))], name)
    def lathe(s, prof, name, n=16, x=0, y=0, smooth=True):
        vs = [(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n), z) for r, z in prof for i in range(n)]
        s.add(vs, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)], name, smooth)
    def ball(s, x, y, z, r, name, n=10, sz=1, sx=1, sy=1, rnd=0, seed=0):
        R = random.Random(seed); vs, fs = [(x, y, z + r * sz)], []; m = n // 2 + 1
        for i in range(1, m):
            t = math.pi * i / m
            for j in range(n): q = r * (1 + rnd * (R.random() - .5)); vs.append((x + q * sx * math.sin(t) * math.cos(2 * math.pi * j / n), y + q * sy * math.sin(t) * math.sin(2 * math.pi * j / n), z + q * sz * math.cos(t)))
        vs.append((x, y, z - r * sz)); L = len(vs) - 1
        for j in range(n): fs.append((0, 1 + j, 1 + (j + 1) % n)); fs.append((L, L - n + (j + 1) % n, L - n + j))
        for i in range(m - 2):
            for j in range(n): a = 1 + i * n; fs.append((a + j, a + n + j, a + n + (j + 1) % n, a + (j + 1) % n))
        s.add(vs, fs, name, True)
    def mesh(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.v], [], s.f)
        for n in s.names: me.materials.append(MATS[n])
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.sm)
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(s.uv, np.float32).ravel())
        if any(s.tip): a = me.attributes.new("tip", "FLOAT", "POINT"); a.data.foreach_set("value", np.array(s.tip, np.float32))
        a = me.attributes.new("pane", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.repeat(np.array(s.pane, np.float32), 3)); me.update()
        return me
    def obj(s, name, col, bevel=0., at=(0, 0, 0), rz=0):
        o = bpy.data.objects.new(name, s.mesh(name)); col.objects.link(o); o.location = at; o.rotation_euler[2] = rz
        if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40); b.harden_normals = False
        return o

def inst(src, col, at, rz=0, k=1, name=None):
    o = bpy.data.objects.new(name or src.name, src.data); col.objects.link(o); o.location = at; o.rotation_euler[2] = rz; o.scale = (k, k, k) if not isinstance(k, tuple) else k
    for m in src.modifiers:
        q = o.modifiers.new(m.name, m.type)
        if m.type == "BEVEL": q.width, q.segments, q.limit_method, q.angle_limit = m.width, m.segments, m.limit_method, m.angle_limit
    return o

def collection(name, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
