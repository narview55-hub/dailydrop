# Daily Drop

A static shop for digital downloads, served by GitHub Pages at https://narview55-hub.github.io/dailydrop/

- `index.html` lists the products in `products.json` that have a Stripe checkout link.
- Product files live in `files/` encrypted with AES-256-GCM. Each product's key exists only in the private delivery URL that its Stripe payment link redirects buyers to after payment (`get/#<id>~<key>`). Keys are never committed.
- `tools/add_product.py` encrypts a file, registers the product, and attaches its checkout link.
- `tools/build_pages.py` builds a static page per live product (`p/<id>.html`, with optional `details` bullets and `preview` images from `img/`) and `sitemap.xml`. Run it after `add`/`link`/`hide`.
