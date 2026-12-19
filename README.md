# Marketplace Creative OS

A test-first, evidence-driven production system for accurate, conversion-oriented marketplace product galleries.

## Mission
Turn verified product information and original assets into coherent marketplace galleries through research, marketing strategy, creative direction, image generation, product-preserving compositing, and quality assurance.

## Operating principles
1. Product truth before creative claims.
2. Original packaging is the visual source of truth.
3. One image, one primary buyer question.
4. AI creates scenes; deterministic compositing protects product identity and typography.
5. Every claim is traceable; unknown facts stay unknown.
6. Skills are test-first: evals → baseline → skill → regression.
7. 90/100 minimum score; hard-fail defects always block approval.

## Quick start
```bash
python -m unittest discover -s tests -v
```

## Status
Foundation v0.2. Product Researcher, Marketplace Marketing Strategist, and Creative Director contracts are implemented with adversarial eval suites and structural tests. The remaining three specialist skills are still pending. LLM semantic evals require model execution and human review; structural tests alone do not certify behavior.

## Repository map
- `AGENTS.md`: global operating contract
- `docs/`: design, workflow, implementation, quality gates, decisions
- `skills/`: modular Agent Skills
- `schemas/`: machine-readable contracts
- `examples/`: product fixtures
- `tests/`: local contract tests
