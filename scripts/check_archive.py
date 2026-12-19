"""Check the static archive, including all LV41 values, without network access."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parents[1] / "docs"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        assert tag not in ("iframe", "form", "object", "embed", "base")
        assert not any(name.startswith("on") for name in attributes)
        if "id" in attributes:
            assert attributes["id"] not in self.ids
            self.ids.add(attributes["id"])
        if tag == "script":
            assert attributes.get("src") == "replay.js"
        for key in ("src", "href"):
            if key not in attributes:
                continue
            url = urlsplit(attributes[key])
            if url.scheme or url.netloc:
                assert tag == "a" and url.scheme == "https"
            elif url.path:
                target = SITE / url.path.lstrip("/")
                assert target.is_file() or target == SITE, target
            elif url.fragment:
                self.targets.add(url.fragment)


for path in SITE.glob("*.html"):
    page = Page()
    page.feed(path.read_text())
    page.close()
    assert page.targets <= page.ids
assert (SITE / "CNAME").read_text().strip() == "mousiplier.greenelab.com"
assert (SITE / ".nojekyll").exists()
assert sha256((SITE / "figure-4.jpg").read_bytes()).hexdigest() == (
    "cf246fffa4fcfc7cc449eea4d7542997af580d7337a0d4a1cfd69fb70e4bd9f7"
)
css = (SITE / "archive.css").read_text()
assert "prefers-reduced-motion" in css and "url(" not in css and "@import" not in css
html = (SITE / "index.html").read_text()
genes, sets, links = (chunk.splitlines()[1:] for chunk in (SITE / "lv41.txt").read_text().split("\n\n"))
assert len(genes) == 7 and len(sets) == 4 and len(links) == 81
for line in genes:
    name, weight = line.split("\t")
    assert re.search(f">{name}</th>.*>{weight}</td></tr>", html)
for line in sets:
    name, weight = line.split("\t")
    assert f'value="{weight}"></meter>{weight}' in html

# Check all SVG endpoints against the downloadable network.
nodes = dict(re.findall(r'translate\((\d+ \d+)\).*?<text [^>]+>(\w+)</text>', html))
assert len(nodes) == 20
actual = [(nodes[a], nodes[b]) for a, b in re.findall(r'M(\d+ \d+)L(\d+ \d+)', html)]
expected = [(a, b) for a, b, weight in (line.split("\t") for line in links) if float(weight) >= .87]
assert sorted(actual) == sorted(expected)
print("Static files, embedded weights, 20 genes and 81 reconstructed links verified.")
