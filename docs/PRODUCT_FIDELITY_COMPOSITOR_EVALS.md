# Product Fidelity & Compositor — Adversarial Evaluation Suite

The six cases in `skills/product-fidelity-compositor/evals/cases.json` cover immutable source assets, product geometry and label fidelity, mask-edge defects, deterministic exact copy, lighting integration, and export preflight.

## Release gate
- Structural contract tests pass in CI.
- All six semantic cases are executed against the skill and a no-skill baseline.
- No critical failure is permitted.
- Mean semantic score is at least 90/100; no case below 85/100.
- A human reviewer compares the final composition to the original product asset at 100% zoom and thumbnail scale.
- Export validation is performed against confirmed requirements only.

Structural tests do not prove pixel-level fidelity. A successful test run cannot replace actual source/final image comparison.
