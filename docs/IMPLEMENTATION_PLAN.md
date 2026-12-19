# Implementation Plan

## Current release state
- Foundation, Product Researcher, Marketplace Marketing Strategist, and Creative Director: skill contracts and structural tests are present.
- Image Generation Engineer: adversarial eval cases, structural contract tests, and hardened skill contract are now present.
- Product Fidelity & Compositor and Elite Visual Auditor: initial skill contracts exist; dedicated adversarial suites and deeper implementation remain.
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
- Future adapters only after provider capability review
Acceptance: six adversarial cases pass semantic review; no fabricated provider controls; no candidate approved without actual render inspection.

## Phase 5 — Product Fidelity & Compositor
- Immutable original asset inventory and checksums
- Source resolution / crop / transparency / mask preflight
- Protected product layer and deterministic typography
- Shadow integration without package alteration
- Export validation (dimensions, format, color mode, integrity)
Acceptance: original packaging remains faithful; no label redraw/warp; reproducible export report and visual inspection.

## Phase 6 — Elite Visual Auditor
- Evidence-linked factual and visual checks
- Weighted rubric and non-compensating hard fails
- Root-cause correction report and release decision
Acceptance: every slide inspected at thumbnail and 100% scale; hard fails block regardless of average score.

## Phase 7 — Orchestration
- Versioned run manifest and artifact registry
- Pipeline CLI with fail-closed gates
- Regression tests and CI artifact reports
Acceptance: reproducible workflow; incomplete inputs or failed gates stop release.

## Next execution sequence
1. Finish Image Generation Engineer semantic eval and inspect its handoff against Creative Director and Compositor contracts.
2. Build Product Fidelity & Compositor tests first, then harden its skill and add asset/export validation scripts.
3. Build Elite Visual Auditor tests and machine-readable quality report validation.
4. Define end-to-end run manifest and pipeline orchestration only after individual gates are reliable.
5. Run the first real product pilot only when original packshots and verified product evidence are supplied.

## Priority
P0 truth/evidence and fail-closed quality gates. P1 marketing and art direction. P2 protected compositing and deterministic text. P3 provider adapters and automation. P4 batch workflow/UI.

## Non-goals for v1
No autonomous Uzum publishing, no guaranteed sales lift, no automatic authenticity certification, no custom model training, and no unreviewed one-click gallery publishing.
