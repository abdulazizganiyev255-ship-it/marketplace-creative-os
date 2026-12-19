# Implementation Plan

## Current release state
- Product Researcher, Marketplace Marketing Strategist, Creative Director: skill contracts, adversarial eval suites, and structural tests are present.
- Image Generation Engineer: six adversarial eval cases, structural contract tests, and hardened provider-neutral production contract are present.
- Product Fidelity & Compositor: six adversarial eval cases, structural contract tests, hardened fidelity contract, and source/export release requirements are present.
- Elite Visual Auditor: six adversarial eval cases, contract tests, hardened audit protocol, and fail-closed quality-report schema are now present.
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
Acceptance: each slide reviewed at thumbnail and 100% scale; hard fails block regardless of average score; PASS report requires >=90 and zero hard failures.

## Phase 7 — Orchestration
- Versioned run manifest and artifact registry
- Pipeline CLI with fail-closed gates
- Regression tests and CI artifact reports
Acceptance: reproducible workflow; incomplete inputs or failed gates stop release.

## Next execution sequence
1. Verify current CI across compositor and auditor changes; fix any contract mismatch from exact failure logs.
2. Add a deterministic Product Truth / Conversion Map / Style Lock / asset-manifest run bundle contract.
3. Implement source asset checksum and image export preflight utilities with dependency and format tests.
4. Build pipeline CLI with explicit state transitions: BLOCKED → READY_FOR_GENERATION → READY_FOR_COMPOSITING → READY_FOR_AUDIT → APPROVED or REJECTED.
5. Execute semantic evals and human review for all six specialist skills.
6. Run the first real product pilot only after original packshots, verified listing facts, and approved copy are supplied.

## Priority
P0 truth/evidence and fail-closed quality gates. P1 marketing and art direction. P2 protected compositing and deterministic text. P3 provider adapters and automation. P4 batch workflow/UI.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
