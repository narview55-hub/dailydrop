# Daily Drop

Ready-made spreadsheets, printable trackers and logbooks for the paperwork you put off. Pay once by card, download instantly.

**Shop: https://narview55-hub.github.io/dailydrop/**

<!-- readme-products:start -->
## Products

- [Maryland FAMLI Contribution & Quarterly Report Tracker 2027: Spreadsheet + Printables](https://narview55-hub.github.io/dailydrop/p/maryland-famli-contribution-quarterly-re-49ccae.html): $9.00
- [Connecticut Paid Sick Leave Tracker 2027: Spreadsheet + Printables](https://narview55-hub.github.io/dailydrop/p/connecticut-paid-sick-leave-tracker-2027-63d6ae.html): $9.00
- [Summer Camp & Childcare Planner 2027: Spreadsheet + Printables](https://narview55-hub.github.io/dailydrop/p/summer-camp-childcare-planner-2027-sprea-5c6023.html): $9.00
- [Nanny & Household Employee Payroll Tracker 2026 & 2027: Spreadsheet + Printables](https://narview55-hub.github.io/dailydrop/p/nanny-household-employee-payroll-tracker-b2e285.html): $12.00
- [Mileage Log 2026 & 2027: Spreadsheet + Printable Logbook](https://narview55-hub.github.io/dailydrop/p/mileage-log-2026-2027-spreadsheet-printa-b96012.html): $7.00
- [1099 Contractor & W-9 Tracker 2026 & 2027: Spreadsheet + Printables](https://narview55-hub.github.io/dailydrop/p/1099-contractor-w-9-tracker-2026-2027-sp-7581be.html): $9.00
- [2026 Year-End Review & 2027 Goal Workbook](https://narview55-hub.github.io/dailydrop/p/2026-year-end-review-2027-goal-workbook-7c7f1c.html): $7.00
- [No-Buy & Low-Buy Year 2027 Tracker](https://narview55-hub.github.io/dailydrop/p/no-buy-low-buy-year-2027-tracker-69bcf8.html): $7.00
<!-- readme-products:end -->

## How the shop works

A static shop for digital downloads, served by GitHub Pages at https://narview55-hub.github.io/dailydrop/

- `index.html` lists the products in `products.json` that have a Stripe checkout link.
- Product files live in `files/` encrypted with AES-256-GCM. Each product's key exists only in the private delivery URL that its Stripe payment link redirects buyers to after payment (`get/#<id>~<key>`). Keys are never committed.
- `tools/add_product.py` encrypts a file, registers the product, and attaches its checkout link.
- `tools/build_pages.py` builds a static page per live product (`p/<id>.html`, with optional `details` bullets and `preview` images from `img/`), `sitemap.xml`, the static product list in `index.html` and the product list in this README. Run it after `add`/`link`/`hide`.
- Free tool pages are hand-written `.html` files in the site root (for example `mileage-deduction-calculator-2026.html`). They link to related products, appear in the home page's Free tools section and go into `sitemap.xml`. A product's optional `tool` field links its page to one.
- `tools/indexnow.py` and `.github/workflows/indexnow.yml` tell IndexNow search engines (Bing and partners) about new or changed pages after each push. The public IndexNow key is the `.txt` file in the site root.
