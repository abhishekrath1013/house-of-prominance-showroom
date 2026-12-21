"""Build both deliverables from src/snippet.html.
Usage:  python build.py [https://your-site.com/wp-content/uploads/house-of-prominance]
Outputs: index.html                        -> the Vercel / static-hosting site (uses ./images)
         wordpress/wpbakery-raw-html.html  -> paste into a WPBakery Raw HTML element (uses the URL above)
"""
import sys, re, pathlib
root = pathlib.Path(__file__).parent
src = (root/"src/snippet.html").read_text(encoding="utf-8")
base = (sys.argv[1] if len(sys.argv) > 1 else "https://YOUR-SITE.com/wp-content/uploads/house-of-prominance").rstrip("/")
def tidy(t):
    t = re.sub(r"<!--.*?-->\s*", "", t, flags=re.S)           # drop comments
    t = "\n".join(l for l in t.splitlines() if l.strip())      # no blank lines (wpautop safe)
    return t
def scope_css(css, pfx="#hop-root"):
    """WordPress themes ship ID-based rules (e.g. '#wrap p', '#wrap h1') that beat plain class selectors.
    Prefix every selector with the page's own ID so this page's styles win, exactly as on the static site."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, pos = [], 0
    while True:
        i = css.find("{", pos)
        if i < 0: break
        depth, j = 1, i + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0); j += 1
        prelude, body = css[pos:i].strip(), css[i + 1:j - 1]
        pos = j
        if prelude.startswith(("@media", "@supports")):
            out.append(prelude + "{\n" + scope_css(body, pfx) + "\n}")
        elif prelude.startswith("@"):
            out.append(prelude + "{" + re.sub(r"\s*\n\s*", " ", body.strip()) + "}")
        else:
            sels = []
            for sel in (x.strip() for x in prelude.split(",")):
                if sel.startswith(("html", ".lenis")): sels.append(sel)
                elif re.match(r"\.hop(?![\w-])", sel): sels.append(pfx + sel[4:])
                else: sels.append(pfx + " " + sel)
            body = re.sub(r"\s*\n\s*", " ", body.strip())
            # the theme forces 'font-family: Open Sans !important' on p/h1-h6, so ours must be !important too
            body = re.sub(r"(?<![\w-])(font-family\s*:[^;}]*?)\s*(;|$)", lambda m: m.group(1) + "!important" + m.group(2) if "important" not in m.group(1) else m.group(0), body)
            out.append(",".join(sels) + "{" + body + "}")
    return "\n".join(out)
def wp_scope(html):
    return re.sub(r"(<style>)(.*?)(</style>)", lambda m: m.group(1) + "\n" + scope_css(m.group(2)) + "\n" + m.group(3), html, count=1, flags=re.S)
out = root/"wordpress"; out.mkdir(exist_ok=True)
(out/"wpbakery-raw-html.html").write_text(wp_scope(tidy(src).replace("{{IMG}}", base)), encoding="utf-8")
site = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>House of Prominance Delhi · Inaugural Week 23–31 December 2026</title>'
        '<meta name="description" content="An exceptional world of elevated living. Windows, interiors, seating and architectural surfaces under one roof. Visit the House of Prominance Experience Centre, Delhi, 23–31 December 2026.">'
        '<meta name="theme-color" content="#0b1a2d">'
        '<link rel="icon" href="/favicon.ico" sizes="any">'
        '<link rel="icon" type="image/png" sizes="32x32" href="images/favicon-p-32.png">'
        '<link rel="icon" type="image/png" sizes="192x192" href="images/favicon-p-192.png">'
        '<link rel="apple-touch-icon" href="images/apple-touch-icon-p.png">'
        '<meta property="og:title" content="House of Prominance · Delhi">'
        '<meta property="og:description" content="Windows, interiors, seating and architectural surfaces, brought together under one roof. Inaugural week 23–31 December 2026.">'
        '<meta property="og:type" content="website">'
        '<style>html,body{margin:0;background:#f8f4ed}</style></head><body>\n'
        + tidy(src).replace("{{IMG}}", "images").replace('data-endpoint=""', 'data-endpoint="/api/visit"') + "\n</body></html>")
(root/"index.html").write_text(site, encoding="utf-8")
print("index.html (Vercel)", (root/"index.html").stat().st_size//1024, "KB")
print("base url:", base)
print("wpbakery-raw-html.html", (out/"wpbakery-raw-html.html").stat().st_size//1024, "KB")
