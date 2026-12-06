"""Builds the three mockup directions and the index page. Run: python3 build.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import dir_a, dir_b, dir_c, index_page

for folder, mod in (("a-gallery-first", dir_a), ("b-story-first", dir_b), ("c-matrix-first", dir_c)):
    for name, html in mod.all_pages().items():
        with open(os.path.join(ROOT, folder, name), "w", encoding="utf-8") as f:
            f.write(html)
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index_page.html())
print("built")
