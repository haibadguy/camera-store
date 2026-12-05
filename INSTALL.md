# Installation of the planning pack

1. Open the existing Camera Store repository. Inspect Git status and verify the intended legacy baseline. If the branch already exists, switch to it only when safe; otherwise create `rebuild/chapter-3` from the agreed baseline. Do not create a new repository.
2. Copy AGENTS.md and the docs directory into the repository root. Merge with any existing files rather than blindly overwriting them. In particular, preserve actual progress, scoped agent instructions and approved reference images.
3. Add actual PNG mockups to docs/design/references/ and update the reference index. No images are supplied in this pack. Until mockups are approved, use textual FE requirements provisionally.
4. Open the repository in Codex and paste the initial prompt from CODEX_START.md. Keep CODEX_START.md and INSTALL.md as optional local handoff documentation.
5. Provide the verified Chapter 2 OpenAPI schema/service URL and artifact version when available. Keep secrets in environment variables, not docs or Git.

This pack is a proposed specification, not a verified repository audit or a verbatim supervisor transcript. Actual framework, API, scope and supervisor requirements must be reconciled before implementation. The earlier Spring Boot/Django inconsistency is explicitly resolved by inspecting the actual repository rather than migrating by assumption.
