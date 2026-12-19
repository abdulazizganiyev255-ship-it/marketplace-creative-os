# Image Generation Engineer — Adversarial Evaluation Suite

The six cases in `skills/image-generation-engineer/evals/cases.json` test product-asset separation, exact-text handling, provider capability honesty, controlled iteration, unsupported proof cues, and asset provenance.

## Release gate
- All structural contract tests pass.
- All six semantic cases are executed against the skill and a no-skill baseline.
- No critical failure is permitted.
- Mean semantic score must be at least 90/100 and no case below 85/100.
- A human reviewer inspects actual rendered outputs before any image-generation adapter is approved.

Structural tests verify repository contracts only. They do not prove that an LLM follows the skill or that generated images are visually correct.
