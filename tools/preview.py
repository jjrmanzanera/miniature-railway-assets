import json, subprocess, sys, cv2, numpy as np, os
def moments(L): return json.loads(subprocess.check_output(["node", "widget/moments.cjs", json.dumps(L)]))
def draw(M, box=None):
    B = json.load(open("png/boxes.json")); bg = cv2.imread("pics/" + M["base"]).astype(np.float32)
    def lay(p, x, y, w, h, o=1):
        i = cv2.imread(p, -1)
        if i is None: print("missing", p); return
        if i.shape[1] != w: i = cv2.resize(i, (w, h), interpolation=cv2.INTER_LINEAR)
        i = i.astype(np.float32); a = i[..., 3:] / 255 * o; bg[y:y + h, x:x + w] = bg[y:y + h, x:x + w] * (1 - a) + i[..., :3] * a
    for l, op in M["layers"]:
        if l in B: x, y, w, h = B[l]; lay("png/%s-%s.png" % (l, M["cut"]), x, y, w, h, op)
        else: print("no box", l)
    for f in M["fx"]: lay("fx/%s.png" % f, 0, 0, 1092, 1144, .62 if M["night"] and f[:4] in ("rain", "snow", "lake") else 1)
    return bg
if __name__ == "__main__":
    L = json.loads(sys.argv[2]); n = int(sys.argv[3]); s = int(sys.argv[4]); T = [cv2.resize(draw(m), (s, round(s * 1144 / 1092)), interpolation=cv2.INTER_AREA) for m in moments(L)]; T += [T[0] * 0] * (-len(T) % n); cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(T[i:i + n], 1) for i in range(0, len(T), n)], 0).astype(np.uint8), [1, 88])
