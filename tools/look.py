# The darkroom: adds the parts of the light in linear colour, then sky, air, glow and tone
import os; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np, sys, math, json
from geo import fbm, ss
W, H = 1092, 1144
def exr(p):
    import OpenEXR
    c = OpenEXR.File(p).channels(); k = next(iter(c)); a = c[k].pixels if len(c) == 1 else np.dstack([c[q].pixels for q in "RGBA"]); return a.astype(np.float32)

# weights and tints of each part; sky from the top down; air colour and amount; glow
LOOKS = {
 "dawn":     dict(E=(1.55, (1.0, .60, .40)), S=(.62, (.74, .74, 1.0)), L=(.42, (1, .8, .55)), sky=[(.36, .46, .72), (.86, .62, .60), (1.0, .76, .56)], air=((.95, .70, .62), .30), ev=1.12, sun=(.93, .10)),
 "morning":  dict(E=(1.75, (1.0, .84, .62)), N=(.22, (1, .95, .88)), S=(.56, (.80, .89, 1.0)), L=(0, (1, 1, 1)), sky=[(.22, .45, .80), (.52, .72, .92), (.88, .90, .90)], air=((.80, .87, .95), .24), ev=1.0),
 "noon":     dict(N=(1.72, (1.0, .94, .83)), S=(.52, (.80, .90, 1.0)), L=(0, (1, 1, 1)), sky=[(.15, .39, .78), (.40, .66, .92), (.80, .89, .95)], air=((.74, .85, .96), .20), ev=1.0),
 "afternoon": dict(W=(1.70, (1.0, .80, .55)), N=(.28, (1, .92, .80)), S=(.52, (.82, .89, 1.0)), L=(0, (1, 1, 1)), sky=[(.20, .43, .76), (.52, .70, .88), (.94, .89, .80)], air=((.88, .86, .84), .23), ev=1.0),
 "golden":   dict(W=(1.75, (1.0, .62, .32)), S=(.56, (.80, .80, 1.0)), L=(.35, (1, .85, .6)), sky=[(.30, .42, .66), (.86, .68, .52), (1.05, .78, .44)], air=((1.0, .74, .48), .27), ev=1.05, sun=(.06, .12)),
 "sunset":   dict(W=(1.05, (1.0, .42, .26)), S=(.56, (.74, .66, 1.0)), L=(.85, (1, .86, .62)), sky=[(.24, .26, .52), (.72, .40, .50), (1.0, .54, .32)], air=((.86, .50, .50), .30), ev=1.12, sun=(.05, .16)),
 "blue":     dict(E=(.05, (.6, .7, 1)), S=(.40, (.42, .60, 1.0)), L=(1.25, (1, .84, .60)), sky=[(.045, .085, .21), (.12, .19, .36), (.42, .35, .40)], air=((.24, .34, .58), .30), ev=1.25),
 "night":    dict(N=(.115, (.42, .62, 1.0)), S=(.135, (.32, .50, 1.0)), L=(1.42, (1, .84, .60)), sky=[(.012, .030, .085), (.030, .065, .150), (.075, .130, .235)], air=((.075, .13, .25), .24), ev=1.32, stars=1),
 "moon":     dict(N=(.24, (.50, .68, 1.0)), S=(.17, (.36, .54, 1.0)), L=(1.32, (1, .84, .60)), sky=[(.018, .050, .130), (.050, .105, .215), (.115, .190, .310)], air=((.11, .19, .33), .24), ev=1.32, stars=.7, moon=1),
 "grey":     dict(N=(.24, (1, .97, .93)), S=(1.16, (.90, .95, 1.0)), L=(.22, (1, .85, .6)), sky=[(.52, .58, .65), (.66, .71, .76), (.78, .80, .82)], air=((.72, .77, .83), .34), ev=1.0, clouds=1),
 "dim":      dict(S=(.80, (.76, .87, 1.0)), L=(.75, (1, .85, .6)), sky=[(.25, .30, .37), (.36, .42, .50), (.47, .53, .60)], air=((.42, .49, .58), .42), ev=1.05, clouds=1),
 "fog":      dict(N=(.16, (1, .95, .9)), S=(1.08, (.93, .96, 1.0)), L=(.50, (1, .85, .6)), sky=[(.56, .60, .65), (.61, .65, .69), (.64, .67, .70)], air=((.60, .64, .69), .50), ev=1.0, fog=.74),
 "darkcloud": dict(S=(.17, (.42, .58, 1.0)), L=(1.38, (1, .84, .60)), sky=[(.035, .050, .080), (.055, .075, .115), (.085, .110, .155)], air=((.09, .125, .185), .34), ev=1.30, clouds=.5),
 "darkfog":  dict(S=(.19, (.45, .60, 1.0)), L=(1.25, (1, .84, .60)), sky=[(.10, .125, .17), (.12, .145, .19), (.14, .165, .21)], air=((.145, .175, .23), .55), ev=1.25, fog=.72),
}

def tone(x):   # a soft film curve: gentle toe, long shoulder
    a, b, c, d, e = 2.35, .06, 2.25, .55, .13
    y = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
    return y
def srgb(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - .055)

def lin(parts, look, lift=1):
    L = LOOKS[look]; o = None
    for k in "ENWSL":
        if k in L and L[k][0] > 0:
            w, t = L[k]; w = w * lift if k != 'L' else w; a = parts[k][..., :3] * (np.array(t, np.float32) * w)
            o = a if o is None else o + a
    return o

_sky = {}
def sky(look):
    if look in _sky: return _sky[look]
    L = LOOKS[look]; y = np.linspace(0, 1, H)[:, None] / .30; y = np.clip(y, 0, 1); a, b, c = [np.array(q, np.float32) for q in L["sky"]]
    s = np.where((y < .5)[..., None], a + (b - a) * (y / .5)[..., None], b + (c - b) * ((y - .5) / .5)[..., None]); s = np.repeat(s, W, 1).astype(np.float32); X, Y = np.meshgrid(np.arange(W) / W, np.arange(H) / W)
    n = fbm(X * 5.5 + 3, Y * 17, 5, 500); n2 = fbm(X * 2.6, Y * 8 + 7, 5, 520); cl = ss(.10, .55, n + .5 * n2) * (.75 if not L.get("stars") else .25)
    if L.get("clouds"): cl = .5 + .5 * np.clip(n * 1.3, -1, 1); s = s * (.80 + .36 * cl * L["clouds"])[..., None]
    else: s = s + (np.maximum(c * 1.04, s) + .05 - s) * (cl * .62)[..., None]
    if "sun" in L: d = np.hypot((X - L["sun"][0]), (Y - L["sun"][1]) * 1.3); s = s + (np.exp(-d * 5.5) * .5 + .5 * np.exp(-d * 22))[..., None].astype(np.float32) * np.array((1.0, .70, .40), np.float32)
    if L.get("stars"):
        r = np.random.RandomState(8); st = np.zeros((H, W), np.float32)
        for i in range(420): x, yy, v = r.uniform(3, W - 4), r.uniform(3, H * .3), r.rand() ** 4; cv2.circle(st, (int(x * 8), int(yy * 8)), int(8 * (.55 + v * 1.0)), float(.25 + .75 * v), -1, cv2.LINE_AA, 3)
        s = s + st[..., None] * L["stars"] * np.array((.62, .70, .85), np.float32) * (1 - np.clip(cl, 0, 1))[..., None]
    if L.get("moon"): m = np.zeros((H, W), np.float32); cv2.circle(m, (int(.80 * W * 8), int(.052 * W * 8)), int(15.5 * 8), 1.0, -1, cv2.LINE_AA, 3); d = np.hypot(X - .80, Y - .052); s = s + (np.exp(-d * 13) * .16)[..., None] * np.array((.7, .85, 1.0)); s = s * (1 - m[..., None]) + m[..., None] * np.array((.95, .93, .84)) * (.88 + .3 * fbm(X * 60, Y * 60, 2, 9))[..., None]
    _sky[look] = s.astype(np.float32); return _sky[look]

SEASON_EV = {'cut': .62, 'winter': .46, 'late': .72, 'thaw': .74, 'spring': .84, 'summer': .84, 'autumn': .88}
DAYS = {'dawn', 'morning', 'noon', 'afternoon', 'golden', 'sunset', 'grey', 'dim', 'fog'}
def finish(parts, mist, look, crop=None, plain=False, season='summer', gain=None, smoke=None):
    """linear parts -> 8 bit picture. mist: 0 near .. 1 far. crop: place of the parts in the whole picture"""
    L = LOOKS[look]; dark = look not in DAYS and season not in ('winter',); x = lin(parts, look, 1.2 if dark and season == 'cut' else 1.65 if dark and season != 'late' else 1.3 if dark else 1) * (gain if gain is not None else SEASON_EV[season] if look in DAYS else 1); a = parts["S"][..., 3:4]; h, w = x.shape[:2]; k = h / H if crop is None else 1
    air, amt = np.array(L["air"][0], np.float32), L["air"][1]; m = (mist / np.maximum(a[..., 0], .05) if crop is None or True else mist)[..., None]; m = np.where(a > .05, m, 1)
    f = 1 - np.exp(-np.clip(m - .22, 0, 1) ** 1.3 * 1.9 * amt)
    x = x * (1 - f) + air * f * a
    if smoke and crop is None:   # thin smoke over the chimneys, more of it in the cold
        A = np.zeros((h, w), np.float32); R = np.random.RandomState(4); share = {'winter': .8, 'late': .7, 'thaw': .6, 'autumn': .45, 'spring': .3, 'summer': .16}[season]
        for cx, cy in smoke:
            if R.rand() > share: R.rand(40); continue
            lean, tall = R.uniform(.10, .34), R.uniform(34, 62)
            for i in range(34):
                u = i / 33; px, py = (cx + lean * tall * u * (1 + u) + 1.6 * math.sin(u * 7 + cx)) * k, (cy - tall * u) * k; r = (1.6 + 6.2 * u) * k; al = .17 * (1 - u) ** 1.25; x0, x1, y0, y1 = int(px - 3 * r), int(px + 3 * r) + 2, int(py - 3 * r), int(py + 3 * r) + 2
                if x0 < 0 or y0 < 0 or x1 > w or y1 > h: continue
                gx = np.exp(-((np.arange(x0, x1) - px) ** 2) / (2 * r * r)); gy = np.exp(-((np.arange(y0, y1) - py) ** 2) / (2 * r * r)); q = np.outer(gy, gx).astype(np.float32) * al; A[y0:y1, x0:x1] = 1 - (1 - A[y0:y1, x0:x1]) * (1 - q)
        wS, tS = L["S"]; col = np.array(tS, np.float32) * wS * .80
        for kk in "ENW":
            if kk in L: col = col + np.array(L[kk][1], np.float32) * L[kk][0] * .55
        col = col * (SEASON_EV[season] * 1.15 if look in DAYS else 1) + (np.array((.10, .06, .03), np.float32) if look not in DAYS else 0); x = x * (1 - A[..., None]) + col * A[..., None]
    if L.get("fog"):
        yy = (np.arange(h) if crop is None else np.arange(h) + crop[1])[:, None] / (H * k); q = np.clip(.10 + 1.15 * np.clip(m[..., 0] - .08, 0, 1), 0, 1) * L["fog"]; X, Y = np.meshgrid((np.arange(w) + (crop[0] if crop else 0)) / (W * k), (np.arange(h) + (crop[1] if crop else 0)) / (W * k)); q = np.clip(q * (1 + .55 * fbm(X * 3.2, Y * 8, 4, 610)), 0, .97)[..., None]; x = x * (1 - q) + air * q * a
    if crop is None: s = sky(look) if k == 1 else cv2.resize(sky(look), (w, h), interpolation=cv2.INTER_AREA)
    else: s = sky(look)[crop[1]:crop[1] + h, crop[0]:crop[0] + w]
    x = x + s * (1 - a) if not plain else x
    x = x * L["ev"]
    g = np.clip(x - .85, 0, 6).astype(np.float32); s1 = 7 * k   # light spreads a little in the lens
    x = x + cv2.GaussianBlur(g, (0, 0), s1) * .30 + cv2.resize(cv2.GaussianBlur(cv2.resize(g, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA), (0, 0), max(6.5 * k, .5)), (w, h), interpolation=cv2.INTER_LINEAR) * .20
    y = srgb(tone(x * .92)); lum = (y @ np.array((.3, .59, .11), np.float32))[..., None]; y = lum + (y - lum) * 1.05; y = y + .10 * (y - .5) * (1 - (2 * y - 1) ** 2)
    return np.clip(y, 0, 1).astype(np.float32)

def save(y, p, q=86): cv2.imwrite(p, (y[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_PROGRESSIVE, 1, cv2.IMWRITE_JPEG_OPTIMIZE, 1] if p.endswith("jpg") else [])

if __name__ == "__main__":
    base, out, looks, season = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4]
    parts = {k: exr("%s_%s.exr" % (base, k)) for k in "ENWSL" if os.path.exists("%s_%s.exr" % (base, k))}; h, w = parts["S"].shape[:2]
    mist = exr(base + "_D.exr")[..., 0]; ch = json.load(open(base + ".json"))["chimneys"]; T = [finish(parts, mist, l, season=season, smoke=ch) for l in looks]
    n = min(len(T), 3); rows = [np.concatenate(T[i:i + n] + [np.zeros_like(T[0])] * (n - len(T[i:i + n])), 1) for i in range(0, len(T), n)]; save(np.concatenate(rows, 0), out)
