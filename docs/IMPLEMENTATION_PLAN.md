# Implementation Plan

## Current release state
- Product Researcher, Marketplace Marketing Strategist, Creative Director: skill contracts, adversarial eval suites, and structural tests are present.
- Image Generation Engineer: six adversarial eval cases, structural tests, and hardened provider-neutral production contract are present.
- Product Fidelity & Compositor: six adversarial eval cases, structural tests, hardened skill contract, and visual/export release requirements are present.
- Elite Visual Auditor: initial skill contract exists; its adversarial suite and machine-readable report validation are next.
- Semantic LLM evaluations and actual image-render QA are not yet certified. Green structural CI is necessary, not sufficient.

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
Acceptance: six adversarial cases pass semantic review; no fabricated provider controls; no candidate approved without actual render inspection.

## Phase 5 — Product Fidelity & Compositor
- Immutable source asset and checksum record
- Resolution, crop, transparency, geometry, and mask preflight
- Protected product layer and deterministic typography
- Lighting integration without obscuring package information
- Confirmed-spec export validation (dimensions, format, color mode, file integrity)
Acceptance: no product geometry/label alteration, no fabricated pixels, exact copy verified, source-to-final comparison inspected.

## Phase 6 — Elite Visual Auditor
- Evidence-linked factual, product, visual, copy, and technical checks
- Weighted scorecard with non-compensating hard fails
- Root-cause correction report and release decision
Acceptance: each slide reviewed at thumbnail and 100% scale; hard fails block regardless of average score.

## Phase 7 — Orchestration
- Versioned run manifest and artifact registry
- Pipeline CLI with fail-closed gates
- Regression tests and CI artifact reports
Acceptance: reproducible workflow; incomplete inputs or failed gates stop release.

## Next execution sequence
1. Finish and verify Product Fidelity & Compositor CI; do not confuse contract tests with pixel-level fidelity.
2. Add Elite Visual Auditor adversarial evals, contract tests, and quality-report schema validation.
3. Add source-asset checksum and export-preflight scripts only after confirming runtime dependencies and expected formats.
4. Build the run manifest and pipeline CLI with fail-closed status transitions.
5. Run a real product pilot only after original packshots, listing facts, and approved copy are supplied.
6. Execute semantic evals and human visual review before calling the system production-ready.

## Priority
P0 truth/evidence and fail-closed quality gates. P1 marketing and art direction. P2 protected compositing and deterministic text. P3 provider adapters and automation. P4 batch workflow/UI.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
