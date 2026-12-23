# finished cut-outs: colour, soft edge, shadow, light on the ground, steam
import sys, os, glob, json, math, numpy as np, cv2, look, geo
from sprites import LOOP, UP, RK
from PIL import Image
try: import imagequant
except Exception: imagequant = None
LIGHTS = ["dawn", "morning", "noon", "afternoon", "golden", "sunset", "blue", "night", "grey"]
STEAM = {"pioneer", "royal", "timber", "christmas", "golden", "copper"}
import scene as S
def steam(prem, al, at, line, d, l):
    H, W = al.shape; L = look.LOOKS[l]; c = np.array(L["S"][1]) * L["S"][0] * .9
    for k in "ENW":
        if k in L: c = c + np.array(L[k][1]) * L[k][0] * .62
    c = c * (.75 if l in look.DAYS else 1.9) + (0 if l in look.DAYS else np.array((.09, .055, .03))); c = look.srgb(look.tone(np.clip(c, 0, 1.6).astype(np.float32)[None, None]))[0, 0]; R = np.random.RandomState(int(d))
    for i in range(46):
        u = (i + R.rand() * .6) / 46; back = 9.5 * u ** 1.1; p = line.at(d - 1.15 - back); q = (p[0] + R.normal(0, .16 + .5 * u), p[1] + R.normal(0, .1), p[2] + 3.9 + 3.1 * u ** .62 + R.normal(0, .10 + .22 * u)); x, y, z = S.project(q); x -= at[0]; y -= at[1]; r = (2.6 + 12.5 * u ** .8) * (260 / z); a = .46 * (1 - u) ** 1.15 * min(1, .5 + 6 * u); x0, x1, y0, y1 = max(0, int(x - 2.8 * r)), min(W, int(x + 2.8 * r) + 2), max(0, int(y - 2.8 * r)), min(H, int(y + 2.8 * r) + 2)
        if x1 <= x0 or y1 <= y0: continue
        gx = np.exp(-np.abs((np.arange(x0, x1) - x) / r) ** 2.6 / 1.7); gy = np.exp(-np.abs((np.arange(y0, y1) - y) / r) ** 2.6 / 1.7); m = (np.outer(gy, gx) * a).astype(np.float32); sh = 1 - .24 * np.clip((np.arange(y0, y1) - y) / r, -1, 1)[:, None, None]
        prem[y0:y1, x0:x1] = prem[y0:y1, x0:x1] * (1 - m[..., None]) + np.clip(c * sh, 0, 1) * m[..., None]; al[y0:y1, x0:x1] = al[y0:y1, x0:x1] * (1 - m) + m
def develop(f, l):
    z = np.load(f); box = z["box"]; kind, i, n = os.path.basename(f)[:-4].split("-", 2); A = {q: z["a" + q].astype(np.float32) for q in "SNEWLD"}; B = {q: z["b" + q].astype(np.float32) for q in "SNEWLD"}; M = np.clip(A["D"][..., 1], 0, 1); at = (int(box[0]), int(box[1]))
    ya = look.finish(A, A["D"][..., 0], l, crop=at, season="cut"); yb = look.finish(B, B["D"][..., 0], l, crop=at, season="cut"); m = M[..., None]; F = np.clip(np.where(m > .04, (ya - (1 - m) * yb) / np.maximum(m, .04), ya), 0, 1)
    d = cv2.GaussianBlur(ya, (0, 0), .9) - cv2.GaussianBlur(yb, (0, 0), .9); up = np.clip(d / np.maximum(1 - yb, .06), 0, 1).max(-1); dn = np.clip(-d / np.maximum(yb, .06), 0, 1).max(-1); s = np.maximum(up, dn); s = np.clip((s - .045) / (1 - .045), 0, 1) * np.clip((s - .045) / .05, 0, 1); near = cv2.dilate((M > .1).astype(np.uint8), np.ones((75, 75), np.uint8)); near = cv2.GaussianBlur(near.astype(np.float32), (0, 0), 6); hh, ww = s.shape; ey = np.minimum(np.arange(hh) / 14, (hh - 1 - np.arange(hh)) / 14); ex = np.minimum(np.arange(ww) / 26, (ww - 1 - np.arange(ww)) / 26); s = s * near * np.outer(np.clip(ey, 0, 1), np.clip(ex, 0, 1)).astype(np.float32); s3 = s[..., None]; C = np.clip(np.where(s3 > .004, (ya - (1 - s3) * yb) / np.maximum(s3, .004), 0), 0, 1)
    al = M + (1 - M) * s; prem = m * F + (1 - m) * s3 * C; top = 0
    if n in STEAM and kind != "life":
        top = min(58, at[1]); prem = np.pad(prem, ((top, 0), (0, 0), (0, 0))); al = np.pad(al, ((top, 0), (0, 0))); line, d = {"loop": (geo.LAKESIDE, LOOP), "up": (geo.UPPER, UP), "hid": (geo.HIDDEN, [38.0]), "rack": (geo.RACK, RK)}[kind]; steam(prem, al, (at[0], at[1] - top), line, d[int(i)], l)
    im = np.dstack([np.where(al[..., None] > .003, prem / np.maximum(al[..., None], .003), 0), al]); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [at[0], at[1] - top, im.shape[1], im.shape[0]]
def trim(ims):
    a = np.max([i[..., 3] for i in ims], 0) > 5; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]; return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1
def write(im, p):
    if imagequant is None: Image.fromarray(im).save(p); return
    q = imagequant.quantize_pil_image(Image.fromarray(im), dithering_level=.7, max_colors=256, min_quality=0, max_quality=96); q.save(p)
if __name__ == "__main__":
    out = sys.argv[1]; boxes = json.load(open(out + "/boxes.json")) if os.path.exists(out + "/boxes.json") else {}; os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob("cuts/*.npz")):
        k = os.path.basename(f)[:-4]
        if k in boxes: continue
        D = [develop(f, l) for l in LIGHTS]; x0, y0, x1, y1 = trim([d[0] for d in D]); b = D[0][1]; boxes[k] = [int(b[0] + x0), int(b[1] + y0), int(x1 - x0), int(y1 - y0)]
        for l, (im, _) in zip(LIGHTS, D): write(im[y0:y1, x0:x1], "%s/%s-%s.png" % (out, k, l))
    json.dump(boxes, open(out + "/boxes.json", "w"))
