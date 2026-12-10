"""Check all generated links and task/result navigation without a server."""
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

from approved import SITE

class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.refs = []
        self.ids = set()
        self.duplicates = set()
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if id_value := data.get("id"):
            if id_value in self.ids:
                self.duplicates.add(id_value)
            self.ids.add(id_value)
        if tag in ("a", "link"):
            attr = "href"
        elif tag in ("img", "iframe", "script", "audio"):
            attr = "src"
        else:
            return
        if target := data.get(attr):
            self.refs.append(target)

def main(root):
    pages = {p: Document(p) for p in root.glob("*.html")}
    if root / "index.html" not in pages:
        sys.exit("No build found")
    graph = {}
    errors = []
    for path, document in pages.items():
        edges = set()
        errors.extend(f"{path.name}: duplicate #{ident}" for ident in sorted(document.duplicates))
        for raw in document.refs:
            ref = urlsplit(raw)
            if ref.scheme or ref.netloc:
                continue
            target = (path.parent / unquote(ref.path)).resolve() if ref.path else path
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(root) or not target.is_file():
                errors.append(f"{path.name}: missing {raw}")
            elif target in pages and ref.fragment and unquote(ref.fragment) not in pages[target].ids:
                errors.append(f"{path.name}: missing fragment {raw}")
            if target in pages:
                edges.add(target)
        graph[path] = edges
    reached = set()
    todo = deque([root / "index.html"])
    while todo:
        page = todo.popleft()
        if page not in reached:
            reached.add(page)
            todo.extend(graph[page] - reached)
    tasks = {p for p in pages if p.name.startswith("task-")}
    errors.extend(f"{p.name}: unreachable from home" for p in sorted(tasks - reached))
    for path in root.glob("model-*.html"):
        if not graph[path] & tasks:
            errors.append(f"{path.name}: model gallery links to no task")
    if errors:
        sys.exit("\n".join(sorted(set(errors))))
    print(f"Checked {len(pages)} pages, all local links and {len(tasks)} task pages reachable from home")

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SITE / "dist")
