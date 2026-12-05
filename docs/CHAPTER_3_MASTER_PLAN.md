# CHAPTER 3 MASTER PLAN — CAMERA STORE

**Version:** 2.0 | **Target branch:** `rebuild/chapter-3` | **Target release:** `v2.0.0` | **Date:** 2026-12-05 | **Status:** Proposed, pending repository audit and supervisor verification

## 0. Instructions for Codex

This file is the implementation specification for Chapter 3, not evidence that any feature already exists. Read it in full before making changes. Inspect the actual repository, existing AGENTS.md files, migrations, API contract and tests. Report discrepancies. Design the new application architecture from first principles, then selectively reuse verified code. Preserve business capabilities in scope and the actual framework unless evidence supports changing it; do not preserve legacy architecture by default. Do not confuse Camera Store with the separate camera rental project.

Priority: supervisor's verified requirements > actual Chapter 2 contract and artifacts > approved project decisions > this proposed plan > implementation preferences. Do not invent supervisor quotations, model capabilities, experiment results, compatibility facts, API responses or completed tests. Where requirements conflict, record the conflict and use the safest reversible implementation; never silently change scientific semantics. Use Vietnamese for thesis-facing documentation and UI, consistent English identifiers in code.

Assumptions: Chapter 2 provides a working Recommendation API, versioned artifacts and mappings. Its exact contract must be inspected. The previously discussed stack included React/Vite, Django/DRF, PostgreSQL and Redis; a subsequent draft used Spring Boot and FastAPI without direct verification. **Use the actual repository stack; do not migrate frameworks merely because this document mentions alternatives.** FastAPI is an optional serving implementation, not a requirement for Chapter 3. The supervisor's full transcript and latest repository have not been independently verified for this plan.

## 1. Goal and boundaries

Build a coherent camera retail application demonstrating research results, with a traceable flow from UI to business API to recommendation service and back. Chapter 2 owns offline preprocessing, M, X, KG, training, hard constraints, evaluation and exported artifacts. Chapter 3 owns business data, presentation, integration, authentication, purchase flow, runtime behavior logging and operational verification. Recommendation serving performs inference; Kaggle is an experiment environment, not a mandatory always-on production server. Do not retrain on each request. Do not claim recorded interactions immediately update a static model.

Core outcomes: real personalized demo for a known research profile; compatibility-aware results for a supported body/lens context; evidence-backed explanations; usable catalog, cart, order and admin; robust new-user and service-failure behavior; reproducible deployment; thesis diagrams matching actual implementation.

Non-goals: real payment processing, shipping provider integrations, multi-warehouse, supplier ERP, rental workflows, LLM chatbot, new research hypotheses, unnecessary microservices, invented model metrics. Keep wishlist/reviews only if existing and healthy. Scope changes require a decision record.

## 2. Repository decision and safety

**Decision: controlled rebuild in the existing repository on `rebuild/chapter-3`.** Treat the old application as a legacy reference and source of proven business logic, not the architectural foundation. Target release `v2.0.0`; suggested baseline tag `v1.0.0-legacy` (verify available name and correct commit first). No new repository, orphan branch, history rewrite, or automatic framework migration.

Before editing, run `git status --short --branch`, `git branch --show-current`, `git rev-parse HEAD`, inspect existing branches/tags and identify the agreed legacy baseline. If already on `rebuild/chapter-3`, continue there; never recreate it or discard existing work. If on another branch, create/switch only when safe and no user changes would be displaced; otherwise report the blocker. Do not assume main is the correct baseline or pull remote changes automatically. Never push, force push, merge, reset, clean, overwrite user changes or run destructive migrations without explicit authorization.

Rebuild policy:
- Architecture, module boundaries, UI/UX, recommendation integration and documentation: design anew.
- Auth, catalog, cart, orders, validation, assets and data: selectively reuse only after auditing, testing and checking fit with the target architecture.
- Database: redesign logical boundaries and mapping; retain valid data and migration history. Prefer a separate development database for v2, with explicit backup/migration plan for any existing data. Never drop a live database.
- Legacy research pipeline: preserve in baseline/history and move out of Chapter 3 runtime dependencies. If maintained in the same repository, isolate research/serving files and their dependencies. Do not alter Chapter 2 scientific code or artifacts as part of the rebuild without coordination.
- Remove obsolete files only after replacement is verified, references checked, and changes are reviewable. No blanket deletion or parallel duplicate application trees by default.
- Every reuse/rewrite decision must have evidence, rationale, dependencies and a verification path. Do not use invented percentage targets or rewrite code simply to make it look new.

Work with small cohesive local commits when permitted, retaining the baseline. Use separate branches/worktrees for parallel contributors only if coordinated. The release candidate remains on the rebuild branch until owner review. A change to this strategy requires a documented decision and owner approval.

Audit inventory columns: module | paths | current behavior | test evidence | dependencies | KEEP/REFACTOR/REWRITE/REMOVE | effort | risks | target requirement. Check setup, package lockfiles, auth, catalog, cart, order, admin, data, recommendation, UI, CI, migrations, secrets, license, accessibility, test coverage, mock paths. Run safe existing tests and smoke checks. Document exact commands, exit status and blockers. Do not report arbitrary completion percentages.

Outputs: docs/audit/REPO_AUDIT.md, MODULE_INVENTORY.md, GAP_ANALYSIS.md, docs/architecture/DECISIONS.md. Decide reuse before large edits. Use mock service only in test/dev explicitly labeled; do not ship it as live research output.

## 3. Architecture

```mermaid
flowchart TD
  A[Chapter 2: Kaggle offline pipeline] --> B[Versioned artifacts and mappings]
  B --> C[Recommendation serving API]
  U[Customer or Admin] --> F[React frontend]
  F --> D[Business backend]
  D --> E[(Business database)]
  D --> C
  C --> D
  D --> F
```

Business backend is the trust boundary: auth, authorization, input validation, product hydration, prices, stock, orders, timeout and fallback. Browser never directly accesses private model service or internal secrets. Keep model service independent of UI. Use configuration for URLs, timeout, API credentials, currency, version; env.example contains placeholders. Avoid framework replacement. Prefer modular monolith for business service. Cache only if measurable need; key by user/context/model version and invalidate safely. Do not cache private responses across users.

### 3.1 Suggested target tree (adapt to actual repository)

```text
camera-store/
  AGENTS.md
  backend/                   # existing framework, domain modules
  frontend/                  # React features and design system
  ai/                        # optional isolated Chapter 2 code; never imported by business runtime
  contracts/recommendation.openapi.yaml
  docs/
    CHAPTER_3_MASTER_PLAN.md
    audit/
    architecture/
    requirements/
    api/
    database/
    diagrams/
    design/references/
    testing/
    deployment/
    thesis/chapter-3/
  scripts/
  .github/workflows/
  .env.example
  compose.yaml               # if supported by actual stack
  README.md
```

Domain modules: auth, accounts/profile, catalog, inventory, cart, orders, behavior, recommendation/client, recommendation/mapping, recommendation/fallback, admin, shared configuration/security. Keep controllers thin, business logic in service/domain layer, persistence isolated, DTOs validated. Frontend features: auth, catalog, product, consultation, recommendation, account, cart, checkout, orders, admin; shared components, API client, layouts, tokens, utilities. Avoid duplicate service logic and generic abstractions without consumers.

## 4. Requirements and actors

Actors: guest, customer, administrator; recommendation service is an external system actor. P0 = research-critical; P1 = essential business; P2 = optional.

| ID | Requirement | Priority | Acceptance |
|---|---|---|---|
| UC01 | Register/login/logout | P1 | Valid accounts authenticate; duplicate/invalid rejected; logout follows existing session/token policy |
| UC02 | Manage profile | P1 | User reads/updates only own profile |
| UC03 | Manage preferences and owned equipment | P0 | Valid canonical IDs; used only where supported |
| UC04 | Browse catalog | P1 | Active products, pagination, stable ordering |
| UC05 | Search/filter/sort | P1 | Combined filters and empty results correct |
| UC06 | Product detail | P1 | Real images, SKU, specs, price, stock, compatibility context |
| UC07 | Personalized recommendations | P0 | Known mapped demo profile gets actual API result; order preserved |
| UC08 | Consult by supported context | P0 | Valid input sent; unsupported questions omitted |
| UC09 | Compatible lens/body recommendation | P0 | Only verified permitted items, no unsafe fallback |
| UC10 | Explain recommendations | P0 | Actual reason codes/path, no fabricated explanation |
| UC11 | Cart add/update/remove | P1 | Quantity and current stock validated server-side |
| UC12 | Checkout and place order | P1 | Transactional order, server-computed totals, no duplicate retry order |
| UC13 | Order history/detail | P1 | Ownership checked; valid order status |
| UC14 | Admin catalog/categories/brands | P1 | Admin-only validated CRUD; referenced product preserved/deactivated |
| UC15 | Admin order management | P1 | Allowed state transitions only |
| UC16 | Admin user management | P1 | Least privilege, no password exposure |
| UC17 | Capture interaction events | P0 | Correct user/item/event/time; research feedback clearly separate |
| UC18 | Service observability | P2 | Model version, request status, latency, no unnecessary PII |

### 4.1 Use case specifications

For each UC write actor, trigger, preconditions, postconditions, main flow, alternatives, exceptions, business rules and linked acceptance tests. Detailed priority cases:

**UC07:** authenticated known demo account -> resolve versioned user mapping -> invoke API -> validate response -> hydrate product IDs -> preserve rank -> show results with source/version metadata as appropriate -> log request and impression. Unknown mapping -> explicit cold-start. Empty output -> empty state. Error -> labeled fallback. Never assign random existing embedding to real new user.

**UC08/09:** choose canonical owned camera and supported category/constraints -> validate -> invoke compatible recommendation -> hydrate exact variants -> display only permitted candidates -> display explanation if supplied. No compatible candidate -> clear empty state. Unknown mount/variant -> do not claim compatible. Adapter compatibility only when represented and verified. Budget filter uses current business prices, not historical dataset price unless explicitly labeled. Clarify whether filtering is done before or after ranking; do not silently claim full top-K coverage when filtered.

**UC10:** open reason for a returned item -> use structured explanation from same request/model version -> render human-readable text and optional graph path -> missing explanation state. Distinguish verified technical compatibility from reasons the learned model ranked an item. Do not claim causal model reasoning from a KG path alone.

**UC12:** validate login/cart/stock/address -> calculate totals using database -> atomic transaction creates order/items and updates/reserves stock according to policy -> response -> clear only successfully purchased items. Concurrent stock requests must not oversell. Retry uses idempotency or equivalent protection. Demo COD or simulated payment labeled honestly. Failure rolls back. Order lifecycle proposed: PENDING -> CONFIRMED -> SHIPPED -> DELIVERED; cancellation only allowed states, restore stock exactly once if previously deducted. Adapt to existing domain rules.

### 4.2 Nonfunctional requirements

Security: existing supported auth scheme, password hashing, server-side RBAC and object ownership, CSRF protection for cookie auth, CORS allowlist, input validation, parameterized ORM, secrets via environment, no tokens or raw sensitive data in logs. Reliability: timeout, bounded retries only when safe, typed failures, service health/readiness, no UI deadlocks, clean rollback. Performance: pagination and bounded top_k, avoid N+1, measure latency p50/p95 under documented conditions; provisional goals not research results. Accessibility: keyboard navigation, focus visibility, semantic labels, status messages, contrast, alt text. Responsive: 360/390, 768, 1280/1440 widths, no horizontal overflow except intentional tables. Maintainability: lint/typecheck/tests, migrations, versioned docs, deterministic seed. Privacy: anonymized research accounts, no real identity inference from Amazon data, minimal event capture.

## 5. Data design

Audit existing ~25-table proposal; do not introduce tables purely to match count. Logical groups: users/roles/profile/preferences/owned equipment; products/categories/brands/images; camera_specs/lens_specs/mount_types; inventory or stock field; carts/cart_items; orders/order_items/payments; model_user_mappings/model_item_mappings; interactions; recommendation_requests/results (if justified). Wishlist/reviews optional existing modules. Prefer normalized spec tables where used; distinguish SKU/model/variant/mount, and do not infer compatibility by substring.

Data dictionary for each actual table: name, purpose, fields, types, null/default, PK/FK, unique, check/index, deletion policy, example, source. Key integrity: unique SKU; stock >= 0; quantity > 0; money decimal/integer minor units; order item snapshot of name/price; one active cart per customer if applicable; mapping scoped to model version; exact model item mapping unique according to contract; preserve historical orders; timestamp UTC storage. Define migration rollback or backup approach; seed idempotently; avoid loading entire research dataset into business tables without justification.

Mapping chain: website_product_id/SKU -> canonical model/variant -> dataset ASIN -> model item index. User mapping: website demo profile -> research anonymized user ID -> model user index. Validate namespace/version and coverage. Prior dataset figures (70,424 users, 28,867 items, 622,997 interactions, 60 canonical specifications) are historical context; verify final artifacts and report actual figures only. Do not assume all 28,867 items map to sellable catalog or all users have known equipment. Record coverage, unmapped, ambiguous, inactive and out-of-stock counts separately. Select representative seed catalog from verified coverage, including positive/negative compatibility and empty case. Document image provenance and license; use local placeholders when no licensed image.

## 6. Recommendation API contract

Obtain actual OpenAPI/schema/examples from Chapter 2 before integration. Suggested operations (not mandatory endpoint names): GET health/readiness, GET model info, POST recommend (mode personalized/compatible/consultation if supported), explanation embedded or separate. Record authentication, base URL, version, required fields, enums, top_k bounds, ID types, units, status codes, timeout, example fixtures, error format, ordering, compatibility semantics, unknown user policy. Do not introduce unsupported fields just to satisfy UI.

Illustrative request:
```json
{"request_id":"demo-001","user_id":"mapped-demo-id","mode":"compatible","context":{"owned_camera_id":"canonical-id","target_category":"lens"},"top_k":10,"include_explanation":true}
```
Illustrative response:
```json
{"request_id":"demo-001","model_version":"example-version","recommendations":[{"item_id":"model-item-id","rank":1,"score":0.873,"compatible":true,"explanation":{"reason_codes":["MOUNT_COMPATIBLE"],"path":["body","mount","lens"]}}]}
```
Examples are synthetic contract fixtures, not model evidence. Do not expose internal scores as probability/confidence unless calibrated and documented. Business API owns product hydration and current prices; use batch lookup, stable ranking, deduplication. Explicitly distinguish requested K, returned K, displayable K; if insufficient mapped products show fewer or request more according to contract. Do not invent extra recommendations. Persist request correlation ID, source (model/fallback), model version, outcome and timing if warranted. Never log private tokens.

### 6.1 Error and cold-start matrix

| Condition | Required behavior |
|---|---|
| Known mapped user | Actual supported inference |
| New/unknown user | Explicit supported cold-start or labeled popular/catalog suggestions |
| Missing equipment ID | Ask for supported selection or disable compatibility mode |
| Unknown compatibility | Exclude from strict compatible recommendations |
| No candidates | Empty result, allow changing criteria |
| Timeout/network/5xx | Bounded wait, friendly error or safe labeled fallback |
| Invalid request/4xx | Validate/return meaningful error; no blind retries |
| Invalid schema/version | Reject result, diagnostic log, safe UI |
| Duplicate IDs | Deduplicate preserving rank |
| Unmapped/inactive items | Exclude, count and log |
| Out of stock | Apply documented business display policy |
| Missing explanation | Show unavailable; do not invent text |
| User clicks recommendation | Capture event; no claim of immediate retraining |

Fallback in compatibility mode must independently preserve verified constraints or return empty. If Chapter 2 does not implement consultation, use separately labeled deterministic business filtering or omit unsupported mode; never represent it as model inference. Set timeout based on measured service behavior; initial config may be 3–5 seconds, adjustable, not an achieved SLA. Avoid retries on order mutation. Contract tests use explicit mock server; live smoke test requires real service and artifacts. Pin model/artifact version; record checksum or manifest when available.

## 7. Frontend specification and design direction

Goal: polished Vietnamese camera retail website, editorial and professional, not generic AI dashboard. Visual references are inspiration or approved target mockups, not evidence of implemented UI. Follow actual repo brand if coherent. Otherwise proposed style: warm off-white #F7F7F4, white #FFFFFF, ink #18201F, muted #68716F, forest accent #24594C, borders #E2E6E2, warning/error colors with accessible contrast. Use a Vietnamese-capable system/Inter-like font already licensed. Base 16px, line-height 1.5, headings 28–48 desktop, mobile 24–32, 8px spacing rhythm, radius 8–12px, restrained shadows, max content width 1280px, desktop gutters 32px and mobile 16px. Use consistent prices in VND, images 1:1 or 4:3, product names readable, no giant empty hero, neon gradients, excessive glassmorphism, arbitrary badges or decorative charts. Keep text and cards consistent. Use available product assets; no invented price/reviews as live data.

### 7.1 Routes and screen-level requirements

| Ref | Route (adapt existing routes) | Screen design and functional requirements |
|---|---|---|
| FE01 | / | Header logo/search/categories/account/cart; editorial hero + consultation CTA; category tiles; popular or labeled personalized shelf; footer. No fake discounts. |
| FE02 | /products | Breadcrumb, title/count, sidebar filters desktop and drawer mobile; search/sort/pagination; 3–4 column grid desktop, 2 mobile where feasible; clear filters; loading/empty/error. |
| FE03 | /products/:id | Image gallery left; name, verified price/stock, variant, qty/add cart right; spec table; compatible suggestions and explanation where supported; mobile stack. |
| FE04 | /consultation | Focused 2-column desktop: equipment and supported constraints form + summary; mobile stacked; clear required/optional; canonical camera selector; submit and reset; no fake questions unsupported by contract. |
| FE05 | /consultation/results | Context summary/edit action; result count; ranked cards with verified compatible status, availability, explanation CTA; empty/error/fallback states. Do not show incompatible items as recommendations. |
| FE06 | /recommendations (including explanation drawer) | Known demo profile or new-user labeled strategy; recommendation shelf/grid, request status, reason drawer; distinguish popularity from personalization. |
| FE07 | /account | Profile, preferences and owned equipment with validated search; order links; clear saved state. |
| FE08 | /cart | Product rows, quantity, remove, server totals, stock changes; summary; checkout CTA. |
| FE09 | /checkout | Contact/address, order summary, labeled payment method, validation, confirm; prevent duplicate submission. |
| FE10 | /orders/:id | Confirmation/reference, status, item snapshots, totals, order history navigation. |
| FE11 | /admin/products | Admin shell, data table, search/filter, create/edit form with specs/variants; validation and empty state. |
| FE12 | /admin/orders | Filterable order table, detail and valid transitions. |
| FE13 | /login and /register | Simple accessible form, clear errors, redirect policy. |
| FE14 | /admin (optional) | Real metrics only; service health/model version if exposed; no synthetic analytics. |

### 7.2 Component acceptance

Header, mobile nav, product card, price display, stock label, filter drawer, pagination, forms, buttons, modal/drawer, reason panel, status messages, skeleton, empty/error state, order summary and admin table. Product card fields: photo, brand/category when useful, name, price, stock, compatibility label only if verified, action. Reason panel shows evidence-backed plain Vietnamese reason and optional actual KG path with accessible text alternative. Display model ranking without implying probability. A missing/ambiguous reason remains unavailable. Do not render hidden mock response as true. Use focus management, keyboard dismissal, visible labels, responsive typography, image fallback, and stable layout. Test 390×844 and 1440×900 plus tablet and 320/360 edge cases.

### 7.3 Reference workflow — mandatory

Store images as `docs/design/references/FE01-home.png`, `FE02-catalog.png`, `FE03-product-detail.png`, `FE04-consultation.png`, `FE05-results.png`, `FE06-explanation.png`, `FE07-account.png`, `FE08-cart.png`, `FE09-checkout.png`, `FE10-order.png`, `FE11-admin-products.png`, `FE12-admin-orders.png`. These are expected names, not claims that files exist. Each reference needs status APPROVED / DRAFT / INSPIRATION, intended viewport, layout cues, must-preserve elements, permitted adaptations, and asset source in `docs/design/references/README.md`. If a file is missing, use written screen requirements and the proposed design tokens for a provisional UI; record that visual approval remains pending; do not claim to have viewed it. Never overwrite approved references with implementation screenshots. Save screenshots to `docs/testing/screenshots/` separately.

Codex should inspect approved reference images directly when image input is available; if CLI cannot open an image, attach it in the Codex app or supply textual layout specification. Do not copy third-party branding or inaccessible details. The layout reference guides hierarchy, spacing, typography and component placement; real contract, data, accessibility and responsiveness override decorative mismatches. After implementation capture desktop/mobile screenshots, compare each to reference, record mismatches and fix significant ones. Use Playwright/browser tooling if available; if unavailable report manual verification needed. Do not claim pixel-perfect match without comparison.

## 8. Implementation phases and dependencies

Phase 0 — audit: baseline, inventory, runnable checks, actual stack, API contract, existing UI screenshots, reuse decision. Exit: evidence-based gap matrix and no destructive changes.

Phase 1 — target design (independent of legacy layout): scope, actors/UC, architecture, ERD/data dictionary, routes, approved reference index, API contract, mapping and cold-start decisions, ADR. Exit: requirements traceability and agreed interfaces. No unsupported feature promises.

Phase 2 — rebuild foundation: config, migration, seed, auth/RBAC, catalog/spec data, profile/owned equipment, business endpoints; port only verified reusable modules into the new boundaries. Exit: tests and clean setup pass or blockers documented.

Phase 3 — new frontend design system and commerce: tokens, shared UI, home/catalog/detail, auth/profile, cart/order/admin; use contract fixtures in dev only. Exit: responsive views, state coverage, integrated business API.

Phase 4 — new recommendation integration vertical slice: contract client, mapping, result hydration, real API, strict compatibility, explanation, fallback and telemetry. First complete one real end-to-end path, then other supported paths. Exit: live integration evidence, known/new user, valid/invalid compatibility, failure scenarios.

Phase 5 — legacy cleanup and hardening: remove obsolete paths only after replacement and dependency checks; concurrency, authorization, error handling, performance measurements, browser E2E, deployment, screenshots; resolve P0/P1 bugs. Exit: reproducible demo from fresh clone with pinned artifacts and explicit environment prerequisites.

Phase 6 — thesis: final diagrams, UC specifications, database dictionary, implementation screenshots, test evidence, limitations, demo script and code/report alignment. Exit: final review and owner-approved release candidate. Never fabricate results or auto-merge.

Suggested schedule (estimate only): day 1 audit; days 1–2 design; days 2–4 backend; days 2–5 FE; days 3–5 integration; days 5–7 hardening; days 2–8 documentation. 3 contributors, reuse and API ready assumed. Re-estimate after audit. Owners proposed: Hải data/mapping/compatibility and validation; Nam backend/integration/deploy; Quyền frontend/explanation/demo. All review interfaces and actual report. Use independent branches/worktrees only if available and agree on contracts/migrations first.

## 9. Verification matrix

Maintain `docs/testing/TEST_MATRIX.md`: test ID, linked requirement, fixture, steps, expected, actual, status (PASS/FAIL/BLOCKED/NOT RUN), evidence, commit, environment. Never mark not-run as pass.

| Test | Scenario | Expected |
|---|---|---|
| T01 | valid/invalid/duplicate login and registration | correct auth and error |
| T02 | guest/customer accesses admin or another order | denied |
| T03 | combined search/filter/sort/pagination | correct stable result |
| T04 | variant/mount identity | correct exact variant |
| T05 | add zero/negative/excess quantity | rejected |
| T06 | manipulated client price | server price authoritative |
| T07 | concurrent checkout and repeat submission | no oversell or duplicate order |
| T08 | invalid order transition/cancel retry | state integrity, stock restored once |
| T09 | known mapped demo profile | real API and preserved result rank |
| T10 | newly registered profile | labeled supported cold-start |
| T11 | same mount valid lens and wrong mount lens | strict compatible set excludes prohibited item |
| T12 | uncertain variant or unknown mount | no false compatibility assertion |
| T13 | no compatible candidates | safe empty state |
| T14 | explanation ID/path mismatches | rejected or unavailable, not fabricated |
| T15 | API timeout/5xx/down | site usable and safe fallback |
| T16 | API malformed/duplicate/unmapped response | controlled error or sanitized output |
| T17 | artifact version mismatch | clear startup/request failure |
| T18 | interaction capture | correct user/item/type/time without immediate training claim |
| T19 | inactive/out-of-stock recommendation | documented display policy |
| T20 | mobile/tablet/desktop, keyboard navigation | usable layout, no accidental overflow |
| T21 | clean install/migration/seed/restart | reproducible and idempotent seed |
| T22 | checkout DB failure | rollback with no partial order |
| T23 | secrets and logs | no committed credentials or token leakage |
| T24 | latency sampling | documented actual p50/p95 and sample size |
| T25 | browser end-to-end: recommendation to purchase | one traceable real flow |

Unit tests: business rules, mapping, error handling. Integration: DB transactions, authorization, contract validation. E2E: customer purchase and admin, real recommendation smoke separately. Use actual repo test commands, lockfile installs, lint/build/typecheck. Record blockers if service credentials, artifacts or browser are unavailable. Do not run expensive training in Chapter 3. CI should run feasible deterministic checks without private artifacts; mark live integration as separately configured.

## 10. Deployment and reproducibility

README: prerequisites and versions, clone, env setup, DB migration, seed, obtain artifacts/service URL, launch, smoke test, demo profiles and troubleshooting. Use compose where supported; health/readiness distinguish DB/service loading. Keep frontend/backend and serving ports configurable. Restrict internal service exposure; no credentials committed. Document data and artifact license, version/checksum, download location and steps. Clean deployment test from fresh environment where possible. Record deployment diagram and exact commit. Do not claim internet deployment if only local. If unavailable service, site remains browsable but demo clearly labels fallback.

## 11. Thesis Chapter 3 outline

3.1 Overview: objectives, scope, architecture, technologies and why selected.
3.2 Analysis: actors, functional/nonfunctional requirements, general Use Case, main UC specifications.
3.3 Design: component architecture, domain/class diagram, sequence diagrams, ERD, data dictionary, API contract and mapping.
3.4 Integration: boundary with Chapter 2, model/version/artifact relationship, personalization, compatibility, explanation, cold-start, fallback and traceability.
3.5 Implementation: actual screenshots of home/catalog/detail/consultation/results/explanation/cart/checkout/admin, describe processing rather than screenshot-only tutorial.
3.6 Verification: environment, actual functional/integration results, performance observations with measurement method, limitations.
3.7 Conclusion: achieved outcomes, limitations and transition to conclusion/future work.

Proposed diagrams: overall architecture; general UC and 2–3 breakdowns if needed; domain class and recommendation integration class; sequence for auth, personalized recommendation, compatible consultation, explanation, order, fallback if useful; actual ERD; deployment; optional activity diagrams. Source editable Mermaid/PlantUML/draw.io where possible and export consistent images. UML relationships and multiplicities derive from code/schema, not guessed. Avoid redundant diagrams for every CRUD. Suggested 25–35 pages if school template allows; not a supervisor requirement. Verify actual instructions and report format before finalizing. Distinguish model metrics in Chapter 2 from system metrics in Chapter 3; historical Recall/NDCG/CRC/CVR not repeated as runtime test results.

## 12. Demo script and acceptance

1. Show architecture and deployed model version.
2. Sign in to disclosed dataset-linked demo profile; show genuine personalized result.
3. Select verified owned body; request compatible lens; explain exclusion based on verified evidence.
4. Open actual explanation, distinguish technical relationship from ranking cause.
5. Add available recommended SKU to cart; checkout; show order history/admin.
6. Show new-user or failure scenario and request correlation/log if time permits.

Definition of Done: baseline traceable; architecture matches code; real API connected; mapping/version validated; strict compatibility verified; explanations grounded; honest cold-start/fallback; core business flow passes; RBAC and concurrency tested; responsive UI and comparison screenshots; no secrets; reproducible setup; test evidence; diagrams and report match final commit; limitations documented. Any blocker leaves relevant criterion BLOCKED, not completed. Final delivery: summary of changes, files, commits, exact test commands/results, known failures, screenshots, migration notes, instructions and remaining decisions. Never claim complete merely because code compiles.

## 13. Operational instructions for autonomous Codex work

Use this document as task backlog. At session start read root AGENTS.md, this file, decisions, contract, references index and progress log. Start with audit; then execute dependency-ordered phases autonomously for safe reversible work. Do not repeatedly ask for trivial preferences. Stop only at genuine blocking external dependencies, destructive operations, credentials, irreconcilable contract conflicts or owner approval boundaries. If blocked, continue independent tasks with clearly labeled test fixtures and report remaining integration. Keep docs/PROGRESS.md updated with date/commit/phase/task/status/evidence/next action. At each phase run relevant checks, fix regressions, update traceability; do not skip phases silently. Use actual source as evidence. Maintain existing user changes. No background promises. Final response concise with evidence.

### Initial Codex prompt (copy into project session)

Read AGENTS.md and docs/CHAPTER_3_MASTER_PLAN.md completely. Work on rebuild/chapter-3 and verify the Git baseline before editing. Perform Phase 0 with evidence; identify actual stack and Chapter 2 API contract. Record audit, target architecture and progress. Then carry out the controlled rebuild in dependency order: design anew, selectively port proven modules, rebuild FE and API integration, and verify before retiring legacy paths. Use actual reference images under docs/design/references/ and their index. If the API is unavailable use labeled contract fixtures only for development/test and continue independent work. Run relevant tests and browser checks after each vertical slice, record actual results and blockers. Keep commits cohesive, never push/merge/destructively reset without approval. Do not claim scientific or UI validation without evidence. Finish with a traceable handoff and remaining work.


## 14. Rebuild-specific release gates

| Gate | Evidence required |
|---|---|
| G0 Baseline | branch, legacy commit/tag, clean or explicitly preserved working state, actual stack, baseline test report |
| G1 Design | architecture decision records, UC-to-route/API/test traceability, schema/mapping, FE screen inventory, verified vs proposed contract fields |
| G2 Foundation | clean environment boot, migrations and seed, auth/RBAC tests, catalog and business data integrity |
| G3 UI | consistent tokens/components, real business API, screenshots at 1440 and 390 widths, reference comparison or explicit MISSING status |
| G4 Research integration | real API version and sample trace, valid identity mapping, strict compatibility, explanation evidence, failure and cold-start tests |
| G5 Cleanup | old routes/imports/dependencies audited, replacement tests pass, no accidental research or user data loss |
| G6 Release candidate | all critical requirements pass, documented exceptions, clean setup, code/report/demo alignment, owner review pending |

Maintain separate statuses for implementation, automated verification, live API verification and visual approval. A fixture-based UI can pass component testing but cannot pass live model integration. Missing mockups are not a reason to halt unrelated work, nor permission to mark visual approval as passed. Keep the current phase and next executable task in `docs/PROGRESS.md`. Continue independent work when a dependency is blocked. Do not treat a phase boundary as a reason to stop when safe next steps exist.
