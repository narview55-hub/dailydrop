#!/usr/bin/env python3
"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver, Yep...) which shop pages are new or changed.

The IndexNow key is public by design: it lives in <key>.txt at the site root (/dailydrop/), which
covers every URL under /dailydrop/. Google does not use IndexNow; it reads sitemap.xml.

  python3 tools/indexnow.py --all                 # every URL in sitemap.xml
  python3 tools/indexnow.py --changed A B         # URLs for files changed between commits A and B
  python3 tools/indexnow.py --all --dry-run       # print what would be sent

Run by .github/workflows/indexnow.yml after each push to main, once GitHub Pages serves the new files.
"""
import argparse, glob, json, os, re, subprocess, sys, urllib.request, urllib.error, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://narview55-hub.github.io/dailydrop/"
HOST = "narview55-hub.github.io"
ENDPOINT = "https://api.indexnow.org/indexnow"


def key_file():
    found = [f for f in glob.glob(os.path.join(ROOT, "*.txt")) if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f))]
    if len(found) != 1:
        sys.exit(f"expected exactly one IndexNow key file in the site root, found {len(found)}")
    return found[0]


def sitemap_urls():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [e.text.strip() for e in ET.parse(os.path.join(ROOT, "sitemap.xml")).getroot().findall("s:url/s:loc", ns)]


def changed_urls(a, b):
    out = subprocess.run(["git", "diff", "--name-only", a, b], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    urls = []
    for f in out.split():
        if f in ("index.html", "products.json"):
            urls.append(SITE)
        elif re.fullmatch(r"(p/)?[^/]+\.html", f) and not f.startswith("get/"):
            urls.append(SITE + f)  # new, changed or removed pages (removed ones let engines drop them)
    return sorted(set(urls))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--changed", nargs=2, metavar=("BEFORE", "AFTER"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    kf = key_file()
    key = os.path.basename(kf)[:-4]
    urls = sitemap_urls() if a.all else changed_urls(*a.changed)
    if not urls:
        print("nothing to submit")
        return
    body = {"host": HOST, "key": key, "keyLocation": SITE + os.path.basename(kf), "urlList": urls}
    print(json.dumps(body, indent=2))
    if a.dry_run:
        return
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    # 200 received, 202 received and key check pending; anything else is a problem worth seeing
    print(f"::notice title=IndexNow::submitted {len(urls)} URL(s), HTTP {code}")
    if code not in (200, 202):
        sys.exit(f"IndexNow returned HTTP {code}")


if __name__ == "__main__":
    main()
