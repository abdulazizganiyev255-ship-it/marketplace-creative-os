# Implementation Plan

## Current release state
- Six specialist skills have adversarial eval cases and structural contracts: Product Researcher, Marketplace Marketing Strategist, Creative Director, Image Generation Engineer, Product Fidelity & Compositor, and Elite Visual Auditor.
- Run Manifest v1.0 schema and lifecycle specification are implemented.
- External repository research is recorded with license checks and explicit adopt/adapt/reject decisions.
- Semantic LLM evaluations and actual image-render QA are not yet certified. Structural CI is necessary, not sufficient.

## Phase 0 — Foundation
- Design and operating specifications
- Product Truth and Quality Report schemas
- Product fixture and validation script
- Skill authoring protocol and CI
Acceptance: structural tests and fixture validation pass.

## Phase 1 — Product Researcher
- Exact product/variant resolution
- Evidence register and source hierarchy
- Conflict/unknown handling
- Claims boundary and supplement safeguards
Acceptance: source-tagged facts, unknowns preserved, unsupported claims blocked; semantic eval + human review.

## Phase 2 — Marketplace Marketing Strategist
- Buyer intent and objections
- Feature-to-benefit map and claim evidence map
- 5–7 image conversion narrative without forced slide count
Acceptance: distinct buyer questions, no unsupported/repetitive claims; semantic eval + human review.

## Phase 3 — Creative Director
- Reference analysis (principles, not imitation)
- Versioned Design DNA / Style Lock
- Mobile-first gallery architecture and slide composition briefs
Acceptance: coherent visual system, meaningful composition variation, product fidelity and proof-cue hard fails; semantic eval + visual review.

## Phase 4 — Image Generation Engineer
- Provider-neutral prompt and negative-constraint contract
- Product/scene/text separation
- Provider capability and provenance manifest
- Controlled one-variable iteration and candidate inspection
Acceptance: semantic cases pass review; no fabricated provider controls; no candidate approved without actual render inspection.

## Phase 5 — Product Fidelity & Compositor
- Immutable source asset and checksum record
- Resolution, crop, transparency, geometry, and mask preflight
- Protected product layer and deterministic typography
- Lighting integration without obscuring package information
- Confirmed-spec export validation
Acceptance: no product geometry/label alteration, no fabricated pixels, exact copy verified, source-to-final comparison inspected.

## Phase 6 — Elite Visual Auditor
- Evidence-linked factual, product, visual, copy, and technical checks
- Weighted scorecard with non-compensating hard fails
- Root-cause correction report and release decision
Acceptance: each slide reviewed at thumbnail and 100% scale; hard fails block regardless of average score.

## Phase 7 — Run Manifest & Artifact Registry
- Strict schema for source facts, approved content, style, assets, generation calls, approvals, and QA reports
- SHA-256 provenance and derivative lineage
- Approval events scoped to plan, representative, gallery, release, and paid calls
- Fail-closed state semantics
Acceptance: invalid hashes, missing required artifacts, and APPROVED without final export/QA report are rejected.

## Phase 8 — Asset Validation & Pipeline CLI
- Image byte/MIME/dimension/alpha checks and checksum utility
- Export validation against confirmed Uzum requirements only
- Provider capability registry and explicit unknown-outcome handling
- CLI with guarded state transitions and resumable run records
Acceptance: deterministic local tests; failed/missing gates prevent forward transition; ambiguous paid call is not retried automatically.

## Phase 9 — Semantic Evaluation & Pilot
- Run all six skill eval suites against skill and no-skill baseline
- Calibrate image QA against licensed, representative source packshots
- Run one end-to-end product pilot with human approval at representative and final release gates
Acceptance: semantic score mean >=90, no case <85, zero critical failures; human review passes actual renders.

## Next execution sequence
1. Verify current CI for the new Run Manifest schema and contract tests.
2. Add a valid synthetic manifest fixture and a schema validation CLI.
3. Implement SHA-256 asset inventory and image preflight utilities with format/size tests.
4. Add provider capability declarations and idempotency/UNKNOWN state handling.
5. Implement the state-transition CLI and end-to-end orchestration tests.
6. Execute semantic evals and a real product pilot only after licensed original packshots and verified product evidence are supplied.

## Priority
P0 truth/evidence and fail-closed gates. P1 product/marketing/design skill quality. P2 asset fidelity and deterministic composition. P3 traceability and safe orchestration. P4 provider adapters and batch automation.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
