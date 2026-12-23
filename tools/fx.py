# weather and rare lights as clear layers over the whole picture, 728 x 763
import numpy as np, cv2, math, sys, os
from PIL import Image
import imagequant
W, H = 728, 763
def cv(): return np.zeros((H, W), np.float32)
def line(m, x, y, dx, dy, w, a): cv2.line(m, (int(x * 16), int(y * 16)), (int((x + dx) * 16), int((y + dy) * 16)), float(a), max(1, int(w)), cv2.LINE_AA, 4)
def dot(m, x, y, r, a): cv2.circle(m, (int(x * 16), int(y * 16)), int(r * 16), float(a), -1, cv2.LINE_AA, 4)
def save(rgb, a, n):
    os.makedirs("fx", exist_ok=True); im = np.dstack([np.clip(rgb, 0, 1) * np.ones((H, W, 3)), np.clip(a, 0, 1)]); im = (im * 255 + .5).astype(np.uint8); imagequant.quantize_pil_image(Image.fromarray(im), dithering_level=.9, max_colors=256, min_quality=0, max_quality=95).save("fx/%s.png" % n)
def rain(n, k, a, seed):
    R = np.random.RandomState(seed); m = cv()
    for i in range(n): u = R.rand(); L = (9 + 17 * u) * k; line(m, R.uniform(-20, W + 10), R.uniform(-20, H), -.20 * L, L, 1, a * (.35 + .65 * u))
    return cv2.GaussianBlur(m, (0, 0), .55)
def snow(n, big, seed):
    R = np.random.RandomState(seed); m = cv()
    for i in range(n): u = R.rand() ** 2.2; dot(m, R.uniform(0, W), R.uniform(0, H), .7 + big * u, .45 + .5 * R.rand())
    m = cv2.GaussianBlur(m, (0, 0), .6); f = cv()
    for i in range(int(n * .03)): dot(f, R.uniform(0, W), R.uniform(0, H), R.uniform(3.2, 5.4), .36)
    return np.maximum(m, cv2.GaussianBlur(f, (0, 0), 1.8))
save(np.array((.80, .87, .93)), rain(520, 1, .42, 1), "rain"); save(np.array((.78, .85, .92)), rain(1150, 1.25, .46, 2) + .05, "rainheavy")
save(np.array((1, 1, 1)), snow(640, 1.7, 3), "snow"); v = cv2.resize(np.random.RandomState(4).rand(9, 7).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); save(np.array((.97, .98, 1)), np.maximum(snow(1500, 2.1, 5), .06 + .14 * v), "snowheavy")
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy, r = .46 * W, .66 * H, .47 * W; d = (np.hypot(X - cx, Y - cy) - r) / 26; rgb = np.zeros((H, W, 3), np.float32); st = [(-.5, (.45, .30, .80)), (-.3, (.25, .45, .95)), (-.1, (.25, .80, .55)), (.1, (.95, .90, .35)), (.3, (1, .60, .25)), (.5, (.95, .28, .25))]
for i in range(3): rgb[..., i] = np.interp(d, [s[0] for s in st], [s[1][i] for s in st])
a = np.exp(-(d / .42) ** 4) * .46 * np.clip((cy - 60 - Y) / 130, 0, 1); save(rgb, a, "rainbow")
def works(seed, spots):
    R = np.random.RandomState(seed); rgb = np.zeros((H, W, 3), np.float32); A = cv()
    for x, y, r, c in spots:
        m = cv(); n = 58
        for i in range(n):
            t = 2 * math.pi * i / n + R.uniform(-.04, .04); q = r * R.uniform(.62, 1.0); p = None
            for j in range(13): u = (j + 1) / 13; z = (x + q * u ** .8 * math.cos(t), y + q * u ** .8 * math.sin(t) * .96 + 11 * u * u); (line(m, p[0], p[1], z[0] - p[0], z[1] - p[1], 1, .25 + .75 * u) if p else None); p = z
            dot(m, *p, 1.35, 1)
        dot(m, x, y, 2.6, 1); g = np.clip(m + cv2.GaussianBlur(m, (0, 0), 2.2) * 1.0 + cv2.GaussianBlur(m, (0, 0), 9) * 1.3, 0, 1); col = np.array(c) + (1 - np.array(c)) * np.clip(m[..., None] - .55, 0, 1) * 1.1; rgb = np.where((g > A)[..., None], col, rgb); A = np.maximum(A, g)
    save(rgb, A, "fireworks%d" % seed)
works(1, [(190, 74, 58, (1, .72, .30)), (375, 44, 46, (.98, .36, .38)), (560, 82, 62, (.55, .80, 1))]); works(2, [(270, 62, 62, (.60, .95, .62)), (470, 92, 52, (1, .80, .42)), (120, 100, 40, (.95, .50, .85)), (640, 50, 40, (1, .45, .32))])
m = cv(); 
for i in range(40): u = i / 40; line(m, 250 + 130 * u, 24 + 34 * u, 3.4, .9, 1 + int(u * 1.6), u ** 1.6)
dot(m, 383, 58, 1.7, 1); save(np.array((.95, .97, 1)), np.clip(m + cv2.GaussianBlur(m, (0, 0), 3) * .8, 0, 1), "meteor")
R = np.random.RandomState(6); m = cv(); P = [(R.uniform(330, 690), R.uniform(500, 700)) for i in range(34)] + [(R.uniform(20, 700), R.uniform(690, 755)) for i in range(26)]
for x, y in P: dot(m, x, y, 1.05, R.uniform(.5, 1))
save(np.array((.93, .97, .50)), np.clip(m + cv2.GaussianBlur(m, (0, 0), 2.6) * 2.2, 0, 1), "fireflies")
rgb = np.zeros((H, W, 3), np.float32); A = cv(); C = [(.86, .47, .11), (.78, .27, .08), (.90, .66, .20), (.60, .22, .10)]
for i in range(70):
    x, y, s, t = R.uniform(0, W), R.uniform(H * .25, H), R.uniform(1.8, 4.2), R.uniform(0, 3.1); m = cv(); cv2.ellipse(m, (int(x * 16), int(y * 16)), (int(s * 16), int(s * 7)), math.degrees(t), 0, 360, 1.0, -1, cv2.LINE_AA, 4); rgb = np.where((m > .02)[..., None], np.array(C[i % 4]), rgb); A = np.maximum(A, m * .92)
save(rgb, A, "leaves")
from geo import fbm
n = fbm(X / 150, Y / 34, 5, 700); q = np.exp(-(((X / W - .645) / .20) ** 2 + ((Y / H - .77) / .068) ** 2) ** 1.4); save(np.array((.93, .95, .97)), np.clip(q * (.46 + .75 * n), 0, .72), "lakemist")
