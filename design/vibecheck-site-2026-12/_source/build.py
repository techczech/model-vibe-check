"""Builds round 3 (e-round-3) and the index page. Rounds 1 and 2 are not rebuilt: their folders stay as published.
Run: python3 build.py   (python3 build.py --all also rebuilds rounds 1 and 2)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import index_page

jobs = []
if "--all" in sys.argv:
    import dir_a, dir_b, dir_c, dir_d
    jobs += [("b-story-first", dir_b), ("c-matrix-first", dir_c), ("d-round-2", dir_d), ("a-gallery-first", dir_a)]
import dir_e
jobs.append(("e-round-3", dir_e))
for folder, mod in jobs:
    os.makedirs(os.path.join(ROOT, folder), exist_ok=True)
    for name, html in mod.all_pages().items():
        with open(os.path.join(ROOT, folder, name), "w", encoding="utf-8") as f:
            f.write(html)
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index_page.html())
print("built", [j[0] for j in jobs])
