#!/usr/bin/env python3
"""Add a product to the Daily Drop shop, or attach its Stripe checkout link.

Encrypt a file and register it (prints JSON with the product id and the
private delivery URL; the key exists only in that URL and must never be
committed):
  python3 tools/add_product.py add --file out/planner.pdf --name "2027 Goal Planner" \
      --desc "A 12-page printable planner." --price 7 --type application/pdf

Attach the Stripe payment link so the product shows in the shop:
  python3 tools/add_product.py link --id <id> --link https://buy.stripe.com/... --plink plink_...

Hide a product from the shop (its download page keeps working for buyers):
  python3 tools/add_product.py hide --id <id>
"""
import argparse, base64, datetime, json, os, re, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(ROOT, "products.json")
FILES = os.path.join(ROOT, "files")
SITE = "https://narview55-hub.github.io/dailydrop/"


def load():
    with open(PRODUCTS) as f:
        return json.load(f)


def save(items):
    with open(PRODUCTS, "w") as f:
        json.dump(items, f, indent=2)
        f.write("\n")


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40]
    return f"{s}-{secrets.token_hex(3)}"


def add(a):
    items = load()
    pid = slug(a.name)
    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    with open(a.file, "rb") as f:
        data = f.read()
    os.makedirs(FILES, exist_ok=True)
    with open(os.path.join(FILES, pid + ".bin"), "wb") as f:
        f.write(nonce + AESGCM(key).encrypt(nonce, data, None))
    items.append({
        "id": pid, "name": a.name, "desc": a.desc, "price": float(a.price),
        "date": datetime.date.today().isoformat(),
        "filename": a.filename or os.path.basename(a.file),
        "type": a.type, "link": None, "active": True,
    })
    save(items)
    k = base64.urlsafe_b64encode(key).decode().rstrip("=")
    print(json.dumps({"id": pid, "delivery_url": f"{SITE}get/#{pid}~{k}"}))


def setfield(pid, **kw):
    items = load()
    for p in items:
        if p["id"] == pid:
            p.update(kw)
            save(items)
            print(json.dumps(p))
            return
    sys.exit(f"no product with id {pid}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--file", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--desc", required=True)
    s.add_argument("--price", required=True)
    s.add_argument("--type", default="application/octet-stream")
    s.add_argument("--filename")
    s = sub.add_parser("link")
    s.add_argument("--id", required=True)
    s.add_argument("--link", required=True)
    s.add_argument("--plink", help="Stripe payment link id (plink_...)")
    s = sub.add_parser("hide")
    s.add_argument("--id", required=True)
    a = ap.parse_args()
    if a.cmd == "add":
        add(a)
    elif a.cmd == "link":
        if not a.link.startswith("https://"):
            sys.exit("link must start with https://")
        setfield(a.id, link=a.link, plink=a.plink)
    else:
        setfield(a.id, active=False)
