# Implementation Plan

## Current release state
- Six specialist skills have 48 adversarial eval cases and structural contracts: Product Researcher (7), Marketing Strategist (6), Creative Director (9), Image Generation Engineer (10), Product Fidelity & Compositor (8), and Elite Visual Auditor (8).
- External GitHub repository research is documented with inspected source files, license checks, and explicit adoption decisions.
- Provider Capability Registry v1.0 now has a strict schema, empty-by-default example, evidence timestamp/source fields, explicit SUPPORTED/UNSUPPORTED/UNKNOWN controls, reference-image limits, timeout/idempotency semantics, pricing provenance, and a validator. No provider is marked verified until official documentation is inspected.
- Image Generation Engineer includes provider capability registry requirements, reference MIME/size preflight, plan-bound paid-call authorization, secret redaction, and UNKNOWN timeout handling. Its adversarial suite has 10 cases.
- Product Fidelity & Compositor now includes dimension-mismatch placement and explicit occlusion/layer-order safeguards. Its adversarial suite has 8 cases.
- Elite Visual Auditor now includes prompt-adherence and conditional interaction-affordance diagnostics. Its adversarial suite has 8 cases.
- Creative Director now chooses a per-slide production route and records marketplace compliance as VERIFIED or NOT_ASSESSED, with no transfer of Amazon rules to Uzum. Its adversarial suite has 9 cases.
- Run Manifest v1.0 schema binds Product Truth, Conversion Map, Style Lock, frozen Gallery Plan, immutable original asset, plan-hash-bound approvals, generation provenance, and fail-closed release metadata.
- Run Manifest validator checks schema, unique IDs, asset lineage, generation references, approval-plan digest consistency, safe relative paths, file sizes, and SHA-256 when file verification is enabled. Image assets with persisted preflight records are re-decoded and checked for hash, size, MIME, dimensions, format, EXIF, and alpha drift; symlinked path components are rejected.
- Approval Event Ledger now validates every historical row against schema, isolates one run ID per ledger, and uses a canonical SHA-256 hash chain with predecessor verification, duplicate rejection, writer locking, and fsync. The chain detects edits unless the entire chain is recomputed; it is not a digital signature.
- Order workspace initializer creates per-order directories outside the repository, pins the exact repository commit, rejects repository-internal workspaces and overwrites, and records that repository mutation is forbidden during order execution.
- Image Asset Preflight Engine is implemented for JPEG/PNG/WebP signature and extension agreement, full decode, size/pixel/dimension limits, alpha/EXIF metadata, SHA-256, symlink rejection, and stable single-snapshot source reads.
- Latest verified full regression CI run #207: 98 tests passed; direct pushes now use focused smoke checks while pull requests retain the full regression suite; one-command order staging, verified Git commit pinning, deterministic decision packet, source image preflight binding, exact persisted-plan digest integration, explicit spend-cap approval gate, Run Manifest image preflight integration, and Olimp Product Truth fixture validation passed.
- Semantic LLM evaluations and actual image-render QA are not yet certified.
- One-command `start_order.py` stages order intake, Product Truth, and source images in an isolated workspace; it preserves submitted request bytes, validates identity/schema, and verifies copied-image SHA-256 and confirms the pinned Git commit exists locally.
- Deterministic order decision packet vertical slice is implemented: strict intake schema, run-context and exact identity checks, Product Truth validation, JPEG/PNG/WebP source image preflight, evidence-bounded slide plan, separate verified/source-reported facts, unsupported-claim blocking, SHA-256 binding to exact persisted intake/Product Truth/source-image/plan bytes, exclusive output writes, and paid generation disabled by default.
- Generation approval gate verifies hash-chained event history, exact plan digest, separate plan and paid-generation approvals, latest decisions, and positive call limits and explicit spend ceilings; it does not execute providers.
- Full order orchestration, human approval interface, provider adapters, deterministic composition, and release packaging are not yet implemented.

## Phase 0 — Foundation
Acceptance: structural tests and Product Truth fixture validation pass.

## Phase 1 — Product Researcher
Acceptance: source-tagged facts, unknowns preserved, unsupported claims blocked; semantic eval + human review.

## Phase 2 — Marketplace Marketing Strategist
Acceptance: distinct buyer questions, no unsupported/repetitive claims; semantic eval + human review.

## Phase 3 — Creative Director
Acceptance: coherent visual system, meaningful composition variation, product fidelity and proof-cue hard fails; semantic eval + visual review.

## Phase 4 — Image Generation Engineer
Acceptance: ten semantic cases pass review; no fabricated provider controls; no candidate approved without actual render inspection; no duplicate paid request after ambiguous timeout.

## Phase 5 — Product Fidelity & Compositor
Acceptance: eight semantic cases pass review; no product geometry/label alteration, no fabricated pixels, dimension mismatch handled without distortion, occlusion does not hide key information.

## Phase 6 — Elite Visual Auditor
Acceptance: eight semantic cases pass review; each slide reviewed at thumbnail and 100% scale; prompt adherence and interaction plausibility checked where relevant; hard fails block regardless of score.

## Phase 7 — Run Manifest & Artifact Registry
Implemented:
- Strict manifest schema and lifecycle specification.
- Source asset SHA-256 identity and derivative lineage fields.
- Plan-hash-bound plan/paid-call approvals.
- Separate representative, gallery, and release approval scopes.
- Manifest validator with path traversal protection, stale-plan approval checks, unique event IDs, and optional on-disk hash/size checks.
Remaining:
- Versioned manifest projection from the append-only event ledger.
- Durable artifact registry implementation/storage adapter.
Acceptance: tampering, missing files, stale plan approvals, and invalid transitions are rejected.

## Phase 8 — Asset Validation & Pipeline CLI
Implemented:
- Image byte/MIME/dimension/alpha checks, full decode validation, EXIF orientation reporting, and SHA-256 checksum utility.
- Original image bytes are read-only; configurable intake limits are documented separately from official marketplace export rules.
Remaining:
- Image color-profile checks and malformed-metadata adversarial cases.
- Export validation against confirmed Uzum requirements only.
- Provider capability registry and explicit unknown-outcome handling.
- CLI with guarded state transitions and resumable run records.
Acceptance: deterministic local tests; failed/missing gates prevent forward transition; ambiguous paid call is not retried automatically.

## Phase 9 — Semantic Evaluation & Pilot
- Run all six skill eval suites against skill and no-skill baseline.
- Calibrate image QA against licensed, representative source packshots.
- Run one end-to-end product pilot with human approval at representative and final release gates.
Acceptance: semantic score mean >=90, no case <85, zero critical failures; human review passes actual renders.

## Next execution sequence
1. Implement deterministic read-only manifest projection from the hash-chained ledger; add process-level concurrency and crash-recovery tests.
2. Build a small human review surface that displays the decision packet and records decisions against the exact plan digest; reject stale approvals after any plan revision.
3. Implement deterministic read-only manifest projection from the hash-chained ledger; add process-level concurrency and crash-recovery tests.
4. Harden image preflight with color-profile and malformed-metadata adversarial cases; keep platform export rules separate.
5. Add export preflight against current, officially sourced Uzum requirements.
6. Add provider capability registry data model and request ledger with idempotency/UNKNOWN handling.
7. Implement guarded state-transition CLI and end-to-end tests.
8. Execute semantic evals and a real product pilot only after licensed original packshots and verified product evidence are supplied.

## Priority
P0 truth/evidence and fail-closed gates. P1 product/marketing/design skill quality. P2 asset fidelity and deterministic composition. P3 traceability and safe orchestration. P4 provider adapters and batch automation.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
