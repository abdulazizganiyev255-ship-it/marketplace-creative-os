# Marketplace Creative OS

A test-first, evidence-driven production system for accurate, conversion-oriented marketplace product galleries.

## Mission
Turn verified product information and original assets into coherent marketplace galleries through research, marketing strategy, creative direction, controlled scene generation, product-preserving compositing, and visual quality assurance.

## Non-negotiable principles
1. Product truth before creative claims.
2. Original packaging is the visual source of truth.
3. One image, one primary buyer question.
4. AI creates scenes; deterministic compositing protects product identity and exact typography.
5. Every factual claim is traceable; unknowns remain unknown.
6. Skills are test-first: adversarial cases → contract tests → skill implementation → regression.
7. Structural CI is necessary but does not replace semantic LLM evaluation or human visual inspection.
8. Hard-fail defects block release regardless of average score.
9. Every production run has immutable source hashes, versioned approvals, generation provenance, and QA evidence.

## Quick start
```bash
python -m unittest discover -s tests -v
python scripts/validate_product_truth.py examples/olimp-rocky-creatine/product-truth.json
python scripts/validate_run_manifest.py path/to/run-manifest.json
python scripts/validate_run_manifest.py path/to/run-manifest.json --root path/to/run --verify-files
```

## Current status
All six specialist skills have adversarial eval suites and structural contracts. Research-derived hardening expanded Image Generation Engineer to 10 adversarial cases, Product Fidelity & Compositor to 8, and Elite Visual Auditor to 8. External repository research, license checks, and adopt/adapt/reject decisions are documented in `docs/EXTERNAL_REPOSITORY_RESEARCH.md`.

Run Manifest v1.0 schema and validator cover Product Truth, Conversion Map, Style Lock, frozen Gallery Plan, immutable source assets, plan-hash-bound approvals, generation provenance, unique event IDs, asset lineage, path safety, and optional file hash/size checks.

Latest verified code CI run #50451185589: 33 tests passed and Olimp Product Truth fixture validation passed. Subsequent changes are documentation-only. Semantic evals and actual rendered-image reviews remain separate release requirements.

## Repository map
- `AGENTS.md`: global operating contract
- `docs/`: design, workflow, external research, implementation, decisions, evaluation gates
- `skills/`: specialist agent skills and adversarial eval cases
- `schemas/`: machine-readable contracts
- `examples/`: product fixtures
- `scripts/`: deterministic validation utilities
- `tests/`: local contract tests
