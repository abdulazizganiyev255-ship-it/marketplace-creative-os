# Elite Visual Auditor — Adversarial Evaluation Suite

The eight cases in `skills/elite-visual-auditor/evals/cases.json` test non-compensating hard failures, claim/evidence traceability, thumbnail-scale legibility, objective scoring, technical export failures, root-cause correction, interaction affordance plausibility, and prompt adherence.

## Release gate
- Contract tests and quality-report schema validation pass.
- All eight semantic cases are executed against the skill and a no-skill baseline.
- No critical failure is permitted.
- Mean semantic score is at least 90/100; no case below 85/100.
- Human review inspects the actual original product source and final rendered/exported assets at thumbnail and 100% scale.

A valid JSON report is not proof that the underlying image is correct. The report schema enforces fail-closed metadata consistency; visual truth still requires human/source comparison.
