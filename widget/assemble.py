# engine + widget + table of boxes + pinned commits -> widget.js
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
rev = json.load(open(here + "/rev.json")); box = json.load(open(here + "/../png/boxes.json"))
e = open(here + "/engine.js").read(); w = open(here + "/widget.head.js").read()
short = "{" + ",".join('"%s":[%s]' % (k, ",".join(map(str, v))) for k, v in sorted(box.items())) + "}"
w = w.replace("/*REV*/{}/*END*/", json.dumps(rev["sets"])).replace('/*ALBUM*/""/*END*/', json.dumps(rev["album"])).replace("/*BOX*/{}/*END*/", short)
os.makedirs(out, exist_ok=True); open(out + "/widget.js", "w").write(e + w); json.dump(box, open(here + "/boxes.json", "w"))
json.dump({"name": "Miniature Railway", "prompt": "Miniature Railway, The Alpine Valley: a purely visual large Home Screen widget with no text, bars, coins or counters. One permanent alpine valley as a luxury cozy 3D miniature that fills the widget (village, Emerald Lake, waterfall, castle, stone viaduct, summit station, depot, forest, hidden valley), always the same map and camera. Trains run on real curves by the absolute clock, with cars that follow the track, tunnels, stops and distance between them; 15 trains to discover. The valley grows by itself with its real age (days 7, 15, 30, 45, 60, 90, 120, 180, 270, 365 and after), has the four seasons, thaw and first snow, animals and people, and rare events drawn from a fixed seed, never at a refresh. Real weather, sunrise and sunset of Zermatt (Open-Meteo, 46.02 N 7.75 E). The birth date never changes. Not opening it costs nothing. A tap moves the camera, a tap on the peaks opens the album with the collection, data and credits. If the weather or the site fails it keeps the last good state, with no error text. No AI calls, no location, no cost.",
  "look": {"level": 4, "style": "Rendered valley", "idea": "The railway valley as it is right now", "hero": "the train in the rendered alpine valley", "verdict": "", "archetype": "picture", "palette": "forest and sage green, alpine turquoise, slate blue, ivory, warm stone, railway burgundy, copper, warm gold at night", "type": "default"},
  "hosts": ["cdn.jsdelivr.net", "api.open-meteo.com"], "location": False, "settings": [], "connector": None,
  "updates": [{"kind": "poll", "origin": "inferred", "minutes": 30}, {"kind": "clock", "origin": "inferred", "every": 15}]}, open(out + "/widget.json", "w"), indent=1)
print(len(open(out + "/widget.js").read()), "characters")
