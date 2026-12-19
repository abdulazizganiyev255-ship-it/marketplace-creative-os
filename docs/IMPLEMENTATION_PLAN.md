# Implementation Plan

## Current release state
- Six specialist skills have adversarial eval suites and structural contracts: Product Researcher, Marketplace Marketing Strategist, Creative Director, Image Generation Engineer, Product Fidelity & Compositor, and Elite Visual Auditor.
- External GitHub repository research is documented with inspected source files, license checks, and adopt/adapt/reject decisions.
- Run Manifest v1.0 schema enforces Product Truth, Conversion Map, Style Lock, frozen Gallery Plan, immutable original asset, plan-hash-bound approvals, positive paid-call authorization, provenance, and fail-closed release metadata.
- Run Manifest validator checks schema, duplicate IDs, asset lineage, generation references, safe relative paths, file sizes, and SHA-256 when file verification is enabled.
- Latest verified structural CI run #50450939402: 31 tests passed; Olimp Product Truth fixture validation passed. Subsequent schema-hardening commits are being revalidated; do not treat the earlier run as verification of later commits.
- Semantic LLM evaluations and actual image-render QA are not yet certified.

## Phase 0 — Foundation
Acceptance: structural tests and Product Truth fixture validation pass.

## Phase 1 — Product Researcher
Acceptance: source-tagged facts, unknowns preserved, unsupported claims blocked; semantic eval + human review.

## Phase 2 — Marketplace Marketing Strategist
Acceptance: distinct buyer questions, no unsupported/repetitive claims; semantic eval + human review.

## Phase 3 — Creative Director
Acceptance: coherent visual system, meaningful composition variation, product fidelity and proof-cue hard fails; semantic eval + visual review.

## Phase 4 — Image Generation Engineer
Acceptance: semantic cases pass review; no fabricated provider controls; no candidate approved without actual render inspection.

## Phase 5 — Product Fidelity & Compositor
Acceptance: no product geometry/label alteration, no fabricated pixels, exact copy verified, source-to-final comparison inspected.

## Phase 6 — Elite Visual Auditor
Acceptance: each slide reviewed at thumbnail and 100% scale; hard fails block regardless of average score.

## Phase 7 — Run Manifest & Artifact Registry
Implemented:
- Strict manifest schema and lifecycle specification.
- Source asset SHA-256 identity and derivative lineage fields.
- Plan-hash-bound plan/paid-call approvals.
- Separate representative, gallery, and release approval scopes.
- Manifest validator with path traversal protection and optional on-disk hash/size checks.
Remaining:
- Append-only event writer and versioned manifest update utility.
- Durable artifact registry implementation/storage adapter.
Acceptance: tampering, missing files, stale plan approvals, and invalid transitions are rejected.

## Phase 8 — Asset Validation & Pipeline CLI
- Image byte/MIME/dimension/alpha checks and checksum utility.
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
1. Revalidate the latest manifest schema hardening commit and fix only failures shown by CI logs.
2. Add an append-only approval/event writer and stale-plan-hash invalidation tests.
3. Build the image asset preflight module (magic-byte MIME detection, dimensions, alpha, size, SHA-256) without changing originals.
4. Add a provider capability registry and idempotent request ledger with UNKNOWN outcome handling.
5. Implement the guarded state-transition CLI and end-to-end tests.
6. Verify current Uzum seller image requirements from official sources before adding platform-specific validators.
7. Execute semantic evals and a real product pilot only after licensed original packshots and verified product evidence are supplied.

## Priority
P0 truth/evidence and fail-closed gates. P1 product/marketing/design skill quality. P2 asset fidelity and deterministic composition. P3 traceability and safe orchestration. P4 provider adapters and batch automation.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
