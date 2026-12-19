# Product Fidelity & Compositor — Adversarial Evaluation Suite

The eight cases in `skills/product-fidelity-compositor/evals/cases.json` cover immutable source assets, product geometry and label fidelity, mask-edge defects, deterministic exact copy, lighting integration, export preflight, dimension mismatch, and occlusion-safe layer ordering.

## Release gate
- Structural contract tests pass in CI.
- All eight semantic cases are executed against the skill and a no-skill baseline.
- No critical failure is permitted.
- Mean semantic score is at least 90/100; no case below 85/100.
- A human reviewer compares the final composition to the original product asset at 100% zoom and thumbnail scale.

Structural tests do not prove pixel-level fidelity. A successful test run cannot replace actual source/final image comparison.
