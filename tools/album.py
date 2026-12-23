import json, os, shutil, base64, glob, collections, io, sys
from PIL import Image
A = "/home/claude/al"; shutil.rmtree(A, ignore_errors=True); os.makedirs(A); shutil.copy("album/index.html", A); shutil.copy("widget/engine.js", A)
B = json.load(open("png/boxes.json")); open(A + "/boxes.js", "w").write("const BOX=" + json.dumps(B, separators=(",", ":")) + ";\n")
uri = lambda p, q: "data:image/webp;base64," + (lambda b: (Image.open(p).save(b, "WEBP", quality=q, method=4), base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
dump = lambda o, n: json.dump(o, open(A + "/" + n + ".json", "w"), separators=(",", ":"))
G = {"a": ["dawn", "morning", "noon", "afternoon"], "b": ["golden", "sunset", "blue"], "c": ["night", "moon", "darkcloud", "darkfog"], "d": ["grey", "dim", "fog"]}; C = {"a": ["dawn", "morning", "noon"], "b": ["afternoon", "golden", "sunset"], "c": ["blue", "night", "grey"]}
for d in sorted(glob.glob("pics/*")):
    for g, L in G.items(): dump({l: uri("%s/%s.jpg" % (d, l), 78) for l in L}, "s-%s-%s" % (os.path.basename(d), g))
P = collections.defaultdict(dict)
for k in B:
    s = "life" if k.startswith("life") else "-".join(k.split("-")[:2])
    for g, L in C.items():
        for l in L: P["p-%s-%s" % (s, g)][k + "-" + l] = uri("png/%s-%s.png" % (k, l), 82)
for k, v in P.items(): dump(v, k)
dump({os.path.basename(f)[:-4]: uri(f, 80) for f in glob.glob("fx/*.png")}, "overlays"); dump({os.path.basename(f)[:-5]: "data:image/webp;base64," + base64.b64encode(open(f, "rb").read()).decode() for f in glob.glob("portraits/*.webp")}, "portraits")
F = sorted(os.listdir(A)); print(len(F), "files", sum(os.path.getsize(A + "/" + f) for f in F) // 2 ** 20, "MB, largest", max((os.path.getsize(A + "/" + f) // 1024, f) for f in F))
