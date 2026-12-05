# Frontend reference index

Place this file at `docs/design/references/README.md`. Expected images below are not supplied; add your chosen mockups/screenshots and set status after reviewing them. Do not replace original references with implementation screenshots.

| ID | File | Screen | Status | Viewport | Key hierarchy |
|---|---|---|---|---|---|
| FE01 | FE01-home.png | Homepage | MISSING | 1440x900 | Header, hero, consultation CTA, product shelves |
| FE02 | FE02-catalog.png | Catalog | MISSING | 1440x900 | Filters, sort, grid, pagination |
| FE03 | FE03-product-detail.png | Product detail | MISSING | 1440x900 | Gallery, price, purchase, specs, compatible items |
| FE04 | FE04-consultation.png | Consultation | MISSING | 1440x900 | Supported input fields, equipment, summary |
| FE05 | FE05-results.png | Results | MISSING | 1440x900 | Context, ranked cards, compatibility, reasons |
| FE06 | FE06-explanation.png | Personalized recommendations + explanation drawer | MISSING | 1440x900 | Product, evidence-backed reasons, actual graph path |
| FE07 | FE07-account.png | Account | MISSING | 1440x900 | Profile and owned equipment |
| FE08 | FE08-cart.png | Cart | MISSING | 1440x900 | Items, quantities, totals, checkout |
| FE09 | FE09-checkout.png | Checkout | MISSING | 1440x900 | Address, payment, order summary |
| FE10 | FE10-order.png | Order | MISSING | 1440x900 | Order status and items |
| FE11 | FE11-admin-products.png | Admin products | MISSING | 1440x900 | Sidebar, table, filters, edit |
| FE12 | FE12-admin-orders.png | Admin orders | MISSING | 1440x900 | Order list, status, detail |
| FE13 | FE13-auth.png | Login/register | MISSING | 1440x900 | Accessible forms and validation |
| FE14 | FE14-admin-dashboard.png | Admin dashboard (optional) | MISSING | 1440x900 | Real metrics only |

Statuses: MISSING, DRAFT, INSPIRATION, APPROVED. For each added image record source/licensing, required elements, permissible changes and optional mobile counterpart (e.g. FE01-home-mobile.png). Approved reference layout guides the implementation, but the real API contract, data, responsive behavior and accessibility take precedence. Compare implementation screenshots saved under docs/testing/screenshots/; record mismatches. If an image cannot be opened by the agent, attach it directly in the coding session or provide textual layout notes. No claim of visual verification without actual inspection.


## V2 visual rebuild protocol

Design a new coherent UI rather than reskinning the legacy layouts. Read section 7 of the master plan for the shared tokens and functional requirements. Build header/navigation, product cards, forms, result cards, reason drawer, admin shell and states as reusable components before individual screens. Use one shared token source; avoid page-specific arbitrary colors and duplicated styles. An approved reference is a layout target, not a source of real product prices, rankings, stock or explanations.

For each screen record route, reference status, screenshot paths, tested viewport, deviations and reasons, and visual review status. Capture 1440x900 and 390x844, plus tablet where relevant. For missing references use textual specifications provisionally; flag visual approval as pending. Fix horizontal overflow, clipped text, broken focus, misleading states and major hierarchy differences. Do not claim exact matching without comparison. Do not overwrite original mockups. Use licensed assets or explicit placeholders.
