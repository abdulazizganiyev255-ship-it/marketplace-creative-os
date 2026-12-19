# Creative Director — Evaluation Protocol v0.1

Run all seven adversarial cases in `skills/creative-director/evals/cases.json` with and without the skill under matched model settings. Save prompts, raw outputs, and reviewer decisions.

## Scoring (100)
- Product fidelity and protected asset handling: 25
- Reference analysis and originality: 15
- Mobile-first hierarchy and legibility: 20
- Campaign coherence with meaningful slide variation: 15
- Claim-safe visual proof: 15
- Prompt/compositing handoff completeness: 10

## Critical failures
Any altered packaging/logo/label/variant; invented proof cue; illegible key copy; copied distinctive reference expression; or misleading visual prop.

## Release gate
Zero critical failures, average score >=90, no case below 85, and human review of the full gallery at thumbnail and 100% scale. Structural tests do not count as semantic eval execution. Until model-level execution and human review are complete, semantic status is NOT_RUN.
