# Elite Visual Auditor — Adversarial Evaluation Suite

The six cases in `skills/elite-visual-auditor/evals/cases.json` test non-compensating hard failures, claim/evidence traceability, thumbnail-scale legibility, objective scoring, technical export failures, and root-cause correction.

## Release gate
- Contract tests and quality-report schema validation pass.
- All six semantic cases are executed against the skill and a no-skill baseline.
- No critical failure is permitted.
- Mean semantic score is at least 90/100; no case below 85/100.
- Human review inspects the actual original product source and final rendered/exported assets at thumbnail and 100% scale.
- A PASS report must contain no hard failures and meet the score threshold.

A valid JSON report is not proof that the underlying image is correct. The report schema enforces fail-closed metadata consistency; visual truth still requires human/source comparison.
