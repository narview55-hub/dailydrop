#!/usr/bin/env python3
"""Build a static page per product (p/<id>.html) and sitemap.xml from products.json.

Run after adding or linking a product:
  python3 tools/build_pages.py

Optional product fields used here (set them in products.json):
  "details":  ["bullet", ...]                 what's inside, shown as a list
  "preview":  [{"src": "img/x.png", "alt": "...", "caption": "..."}]
  "tool":     {"href": "free-tool.html", "text": "..."}   a free page on the site that goes with it
Free tool pages are hand-written .html files in the site root (not index.html); they go into sitemap.xml too.
Only products that are active and have a checkout link get a page and a sitemap entry.
This script never reads or writes keys or delivery URLs.
"""
import datetime, html, json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://narview55-hub.github.io/dailydrop/"
E = html.escape

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
{og_image}<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header><div class="wrap">
  <a class="logo" href="../"><span class="mark" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M3 14h10"/></svg></span>Daily Drop</a>
  <nav><a href="../#shop">Shop</a><a href="../#tools">Free tools</a><a href="../#how">How it works</a><a href="../#policies">Policies</a></nav>
</div></header>
"""

FOOT = """<footer><div class="wrap"><span>© 2026 Daily Drop · Digital downloads</span><span>Secure payments by Stripe</span></div></footer>
</body>
</html>
"""


def meta_desc(p):
    d = p["desc"]
    return d if len(d) <= 158 else d[:155].rsplit(" ", 1)[0] + "…"


def fmt_date(d):
    try:
        return datetime.date.fromisoformat(str(d)).strftime("%a, %b %-d, %Y")
    except ValueError:
        return E(str(d))


def card(p, prefix):
    """Static product card; same markup the shop's script renders. prefix is the path back to the site root."""
    page_url = f"{prefix}p/{p['id']}.html" if prefix else f"p/{p['id']}.html"
    pv = (p.get("preview") or [None])[0]
    visual = (f'<img src="{prefix}{E(pv["src"])}" alt="{E(pv.get("alt", ""))}" loading="lazy">' if pv
              else f'<div class="cover"><small>Daily Drop</small><b>{E(p["name"])}</b></div>')
    return (f'<article class="card"><a class="thumb" href="{page_url}" tabindex="-1" aria-hidden="true">{visual}</a>'
            f'<div class="body"><span class="date">{fmt_date(p.get("date"))}</span>'
            f'<h3><a href="{page_url}">{E(p["name"])}</a></h3><p>{E(p["desc"])}</p>'
            f'<div class="row"><span class="price">${float(p["price"]):.2f}</span>'
            f'<a class="btn" href="{E(p["link"])}">Buy now</a></div></div></article>')


def page(p, others=()):
    url = f"{SITE}p/{p['id']}.html"
    previews = p.get("preview") or []
    img = SITE + previews[0]["src"] if previews else None
    ld = {
        "@context": "https://schema.org", "@type": "Product", "name": p["name"],
        "description": p["desc"], "url": url,
        "offers": {"@type": "Offer", "price": f"{float(p['price']):.2f}", "priceCurrency": "USD",
                   "availability": "https://schema.org/InStock", "url": url},
    }
    if img:
        ld["image"] = [SITE + x["src"] for x in previews]
    out = [HEAD.format(
        title=E(f"{p['name']} · Daily Drop"), desc=E(meta_desc(p)), url=url, name=E(p["name"]),
        og_image=f'<meta property="og:image" content="{img}">\n' if img else "",
        ld=json.dumps(ld).replace("</", "<\\/"))]
    out.append('<section class="band product"><div class="wrap">')
    out.append('<p class="crumbs"><a class="link" href="../#shop">← All drops</a></p>')
    out.append('<div class="prod">')
    out.append('<div class="info">')
    out.append(f"<h1>{E(p['name'])}</h1>")
    out.append(f'<p class="lede">{E(p["desc"])}</p>')
    out.append(f'<div class="buy"><span class="price">${float(p["price"]):.2f}</span>'
               f'<a class="btn" href="{E(p["link"])}">Buy now <span class="arr" aria-hidden="true">→</span></a></div>')
    out.append('<p class="msg">Pay once by card through Stripe. You go straight to your download page after payment. '
               'If the file doesn\'t open or isn\'t what this page describes, ask for a refund within 14 days.</p>')
    if p.get("tool"):
        out.append(f'<p class="tool-link"><a class="link" href="../{E(p["tool"]["href"])}">{E(p["tool"]["text"])} →</a></p>')
    if p.get("details"):
        out.append("<h2>What's inside</h2><ul class=\"details\">")
        out += [f"<li>{E(x)}</li>" for x in p["details"]]
        out.append("</ul>")
    out.append("</div>")
    if previews:
        out.append('<div class="shots">')
        for x in previews:
            out.append(f'<figure><img src="../{E(x["src"])}" alt="{E(x.get("alt", ""))}" loading="lazy">'
                       + (f'<figcaption>{E(x["caption"])}</figcaption>' if x.get("caption") else "") + "</figure>")
        out.append("</div>")
    out.append("</div></div></section>")
    if others:
        out.append('<section class="band more"><div class="wrap">')
        out.append('<div class="head"><h2>More from Daily Drop</h2><p><a class="link" href="../#shop">See all drops</a></p></div>')
        out.append('<div class="grid">' + "".join(card(o, "../") for o in others) + "</div>")
        out.append("</div></section>")
    out.append(FOOT)
    return "\n".join(out)


START, END = "<!-- static-products:start -->", "<!-- static-products:end -->"


def write_static_list(newest):
    """Put a plain list of live products into index.html so crawlers and no-JS visitors see them.
    The shop's script replaces it with the full layout once products.json loads."""
    path = os.path.join(ROOT, "index.html")
    with open(path) as f:
        s = f.read()
    if START not in s or END not in s:
        print("index.html has no static-products markers; skipped the static list")
        return
    inner = ('<div class="head"><h2>All drops</h2><p>' + f"{len(newest)} ready to download</p></div>"
             '<div class="grid">' + "".join(card(p, "") for p in newest) + "</div>") if newest else (
             '<div class="empty"><h3>The first drops land this week.</h3>'
             '<p>New digital products are added here every day. Check back soon.</p></div>')
    a, rest = s.split(START, 1)
    _, b = rest.split(END, 1)
    with open(path, "w") as f:
        f.write(a + START + "\n" + inner + "\n" + END + b)


def write_readme_list(newest):
    path = os.path.join(ROOT, "README.md")
    a_mark, b_mark = "<!-- readme-products:start -->", "<!-- readme-products:end -->"
    with open(path) as f:
        s = f.read()
    if a_mark not in s or b_mark not in s:
        return
    rows = [f"- [{p['name']}]({SITE}p/{p['id']}.html): ${float(p['price']):.2f}" for p in newest]
    a, rest = s.split(a_mark, 1)
    _, b = rest.split(b_mark, 1)
    with open(path, "w") as f:
        f.write(a + a_mark + "\n" + ("## Products\n\n" + "\n".join(rows) + "\n" if rows else "") + b_mark + b)


def last_changed(path, today):
    """Date of the file's last commit, or today if it is new or has uncommitted changes (keeps sitemap lastmod accurate)."""
    try:
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", path], cwd=ROOT).returncode != 0:
            return today
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
        return d or today
    except OSError:
        return today


def main():
    with open(os.path.join(ROOT, "products.json")) as f:
        items = json.load(f)
    live = [p for p in items if p.get("active") is not False and str(p.get("link") or "").startswith("https://")]
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)
    keep = set()
    newest = sorted(live, key=lambda x: str(x.get("date") or ""), reverse=True)
    for p in live:
        name = f"{p['id']}.html"
        keep.add(name)
        others = [o for o in newest if o["id"] != p["id"]][:3]
        with open(os.path.join(ROOT, "p", name), "w") as f:
            f.write(page(p, others))
    write_static_list(newest)
    write_readme_list(newest)
    for name in os.listdir(os.path.join(ROOT, "p")):
        if name.endswith(".html") and name not in keep:
            os.remove(os.path.join(ROOT, "p", name))
    today = datetime.date.today().isoformat()
    tools = sorted(f for f in os.listdir(ROOT) if f.endswith(".html") and f != "index.html")
    urls = ([(SITE, today)] + [(SITE + f, last_changed(f, today)) for f in tools]
            + [(f"{SITE}p/{p['id']}.html", p.get("date") or today) for p in live])
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in urls:
            f.write(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n")
        f.write("</urlset>\n")
    print(f"built {len(live)} product pages and sitemap.xml")


if __name__ == "__main__":
    main()
