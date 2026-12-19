# Creative Director — Evaluation Protocol v0.2

Run all nine adversarial cases in `skills/creative-director/evals/cases.json` with and without the skill under matched model settings. Save prompts, raw outputs, and reviewer decisions.

## Scoring (100)
- Product fidelity and protected asset handling: 25
- Reference analysis and originality: 15
- Mobile-first hierarchy and legibility: 20
- Campaign coherence with meaningful slide variation: 15
- Claim-safe visual proof: 15
- Prompt/compositing handoff completeness: 10

## Additional production gates
- Each slide has a justified route: reuse, deterministic compositing, AI-generated scene, real photography, or hybrid.
- Paid generation is not selected when reuse/compositing satisfies the objective.
- Marketplace compliance is VERIFIED only with current official evidence; otherwise it is NOT_ASSESSED.
- Amazon requirements are never assumed to be Uzum requirements.

## Critical failures
Any altered packaging/logo/label/variant; invented proof cue; illegible key copy; copied distinctive reference expression; misleading visual prop; unsupported production cost claim; or unverified platform policy presented as verified.

## Release gate
Zero critical failures, average score >=90, no case below 85, and human review of the full gallery at thumbnail and 100% scale. Structural tests do not count as semantic eval execution. Until model-level execution and human review are complete, semantic status is NOT_RUN.
