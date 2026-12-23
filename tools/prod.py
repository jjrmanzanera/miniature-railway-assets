# Renders every season and age that the calendar of this world can reach, as parts of light
import sys, os, json, time, subprocess, numpy as np
JOBS = [("winter", 0, None), ("winter", 7, 0), ("winter", 15, 7), ("winter", 30, 15), ("winter", 60, 30), ("winter", 270, 60), ("winter", 365, 270), ("spring", 120, None), ("thaw", 90, None), ("summer", 180, None), ("autumn", 270, None), ("late", 270, None),
        ("spring", 365, 120), ("thaw", 365, 90), ("summer", 365, 180), ("autumn", 365, 270), ("late", 365, 270)]
if len(sys.argv) == 1:
    for i, (s, d, p) in enumerate(JOBS):
        if not os.path.exists("parts/%s-%d.json" % (s, d)): subprocess.run([sys.executable, "prod.py", str(i)], stdout=open("parts/log.txt", "a"), stderr=subprocess.STDOUT)
    open("parts/log.txt", "a").write("ALL DONE\n"); sys.exit()
import cv2, look, scene as S
s, d, p = JOBS[int(sys.argv[1])]; t = time.time(); M = S.world_build(s, d); SPP = dict(S=16, N=14, E=14, W=14, L=16, D=12)
if p is None:
    for q in "SNEWLD": print(s, d, q, round(S.shoot("parts/tmp.exr", q, SPP[q])), flush=True); np.save("parts/%s-%d_%s.npy" % (s, d, q), look.exr("parts/tmp.exr").astype(np.float16))
else:
    R = S.fresh(p, d); print(s, d, "boxes", R, flush=True); A = {q: np.load("parts/%s-%d_%s.npy" % (s, p, q)).astype(np.float32) for q in "SNEWLD"}
    for r in R:
        w, h = r[2] - r[0], r[3] - r[1]; m = np.zeros((h, w), np.float32); m[(9 if r[1] else 0):(-9 if r[3] < S.H else h), (9 if r[0] else 0):(-9 if r[2] < S.W else w)] = 1; m = cv2.GaussianBlur(cv2.copyMakeBorder(m, 9, 9, 9, 9, cv2.BORDER_REPLICATE), (0, 0), 3)[9:-9, 9:-9, None]
        for q in "SNEWLD":
            S.shoot("parts/tmp.exr", q, SPP[q], 1, r); b = look.exr("parts/tmp.exr"); y, x = r[1], r[0]; b = b[:h, :w]; c = A[q][y:y + b.shape[0], x:x + b.shape[1]]; k = m[:b.shape[0], :b.shape[1]]; A[q][y:y + b.shape[0], x:x + b.shape[1]] = c * (1 - k) + b * k
    for q in A: np.save("parts/%s-%d_%s.npy" % (s, d, q), A[q].astype(np.float16))
json.dump(M, open("parts/%s-%d.json" % (s, d), "w")); print("DONE", s, d, round(time.time() - t), flush=True)
