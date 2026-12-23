# parts of light -> finished pictures
import sys, json, os, numpy as np, look
def load(s, d): return {q: np.load("parts/%s-%d_%s.npy" % (s, d, q)).astype(np.float32) for q in "SNEWLD"}, json.load(open("parts/%s-%d.json" % (s, d)))
def make(s, d, looks, out, q=84):
    P, M = load(s, d); m = P.pop("D")[..., 0]
    for l in looks: look.save(look.finish(P, m, l, season=s, smoke=M["chimneys"]), "%s/%s.jpg" % (out, l), q)
if __name__ == "__main__":
    s, d = sys.argv[1], int(sys.argv[2]); L = sys.argv[3].split(",") if len(sys.argv) > 3 else list(look.LOOKS); o = "pics/%s-%d" % (s, d); os.makedirs(o, exist_ok=True); make(s, d, L, o)
