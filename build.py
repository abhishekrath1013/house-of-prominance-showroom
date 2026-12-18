"""Build the WPBakery Raw HTML snippet.
Usage:  python build.py https://your-site.com/wp-content/uploads/house-of-prominance
Outputs: dist/wpbakery-raw-html.html  (paste into the Raw HTML element)
         dist/preview.html            (open locally to preview; uses ../images)
"""
import sys, re, pathlib
root = pathlib.Path(__file__).parent
src = (root/"src/snippet.html").read_text(encoding="utf-8")
base = (sys.argv[1] if len(sys.argv) > 1 else "https://YOUR-SITE.com/wp-content/uploads/house-of-prominance").rstrip("/")
def tidy(t):
    t = re.sub(r"<!--.*?-->\s*", "", t, flags=re.S)           # drop comments
    t = "\n".join(l for l in t.splitlines() if l.strip())      # no blank lines (wpautop safe)
    return t
out = root/"dist"; out.mkdir(exist_ok=True)
(out/"wpbakery-raw-html.html").write_text(tidy(src).replace("{{IMG}}", base), encoding="utf-8")
prev = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>House of Prominance · Delhi</title><style>body{margin:0}</style></head><body>\n'
        + tidy(src).replace("{{IMG}}", "../images") + "\n</body></html>")
(out/"preview.html").write_text(prev, encoding="utf-8")
print("base url:", base)
print("wpbakery-raw-html.html", (out/"wpbakery-raw-html.html").stat().st_size//1024, "KB")
