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
python scripts/append_run_event.py --help
python scripts/start_order.py --request examples/olimp-rocky-creatine/order-request.example.json --product-truth examples/olimp-rocky-creatine/product-truth.json --source-asset /path/to/original-front.jpg --workspace-root ../marketplace-orders --run-id run-olimp-rocky-demo --repository-revision <GIT_COMMIT_SHA>
python scripts/build_decision_packet.py --run-root ../marketplace-orders/run-olimp-rocky-demo
python scripts/render_draft_gallery.py --run-root ../marketplace-orders/run-olimp-rocky-demo
python scripts/check_generation_gate.py --gallery-plan ../marketplace-orders/run-olimp-rocky-demo/05-creative-plan/draft-gallery-plan.json --ledger ../marketplace-orders/run-olimp-rocky-demo/06-approvals/events.jsonl --run-id run-olimp-rocky-demo
python scripts/preflight_image_asset.py path/to/original-packshot.jpg
python scripts/validate_provider_registry.py examples/provider-capability-registry.example.json
```

## Current status
All six specialist skills have 48 adversarial eval cases: Product Researcher (7), Marketing Strategist (6), Creative Director (9), Image Generation Engineer (10), Product Fidelity & Compositor (8), and Elite Visual Auditor (8). Research-derived hardening adds provider capability and paid-call safety, dimension-aware compositing, occlusion checks, prompt adherence, interaction affordance, production-route selection, and marketplace-specific compliance evidence. External repository research, license checks, and adopt/adapt/reject decisions are documented in `docs/EXTERNAL_REPOSITORY_RESEARCH.md`.

Run Manifest v1.0 schema and validator cover Product Truth, Conversion Map, Style Lock, frozen Gallery Plan, immutable source assets, plan-hash-bound approvals, generation provenance, unique event IDs, asset lineage, and optional file hash/size checks. Persisted image preflight records are bound to asset metadata and re-decoded during `--verify-files`; source hash, size, MIME, dimensions, format, EXIF, and alpha drift fail validation. Symlinked path components are rejected. Legacy v1.0 assets without preflight records remain compatible. Approval history is now recorded separately in an append-only JSONL ledger with schema validation, plan-hash binding, duplicate rejection, corruption fail-closed behavior, OS-level writer locking, and fsync. Image Asset Preflight validates JPEG/PNG/WebP signatures, full decoding, dimensions, alpha/EXIF metadata, byte limits, and SHA-256 without modifying original source bytes; its defaults are internal intake guardrails, not Uzum requirements.

Latest verified full regression CI run #207: 98 tests passed. Latest optimized push CI #220 passed 40 focused smoke tests across five critical modules, including draft gallery rendering; Olimp Product Truth and provider registry validation passed. See [CI run #205](https://github.com/abdulazizganiyev255-ship-it/marketplace-creative-os/actions/runs/50454157964). Image preflight now checks JPEG/PNG/WebP signatures, full decode, extension agreement, byte/pixel/dimension limits, alpha and EXIF orientation, SHA-256, symlink rejection, and source stability from a single read-only snapshot. Semantic execution of the 48 adversarial cases and actual rendered-image reviews are not yet complete. Semantic evals and actual rendered-image reviews remain separate release requirements.

## Repository map
- `AGENTS.md`: global operating contract
- `docs/`: design, workflow, external research, implementation, decisions, evaluation gates
- `skills/`: specialist agent skills and adversarial eval cases
- `schemas/`: machine-readable contracts, including the versioned provider capability registry
- `examples/provider-capability-registry.example.json`: empty-by-default provider registry; populate only from current official documentation
- `examples/`: product fixtures
- `scripts/`: deterministic validation utilities
- `tests/`: local contract tests


## Order execution isolation

The Git repository is the immutable, version-pinned production standard. Each order is initialized in a separate workspace outside the repository with `scripts/create_run_workspace.py`; it records and verifies the exact repository commit exists in the local Git object database, and refuses repository-internal paths or run overwrites. Order-specific inputs, approvals, source assets, generated candidates, composites, QA evidence, exports, and logs stay in that external workspace. See [Operating Model](docs/OPERATING_MODEL.md). This initializer establishes isolation but is not yet a complete automated order orchestrator.


## Order decision packet (vertical slice)

1. Start an isolated order with `scripts/start_order.py`; it validates and copies the submitted request, optional Product Truth, and source images into an external workspace, preserving original input bytes and checking copied image hashes. Pin the current Git commit.
2. Copy `examples/olimp-rocky-creatine/order-request.example.json` or create a strict order intake JSON as `01-intake/order-request.json` (contract: `schemas/order-intake.schema.json`).
3. Save the validated Product Truth Sheet as `03-product-truth/product-truth.json`. Put original JPEG/PNG/WebP files under `07-source-assets/` and list their run-relative paths in `source_asset_files`.
4. Run `python scripts/build_decision_packet.py --run-root <external-run-directory>`.
5. Review `05-creative-plan/decision-packet.json` and `draft-gallery-plan.json`. The generator is deterministic, preserves unknowns and conditional claims, separates verified from source-reported facts, blocks claims marked allowed without evidence, checks exact product identity against Product Truth, preflights every listed original image, binds the plan to exact persisted intake/Product Truth/image/plan SHA-256 digests, and refuses symlinks or overwrites of prior decision artifacts. It never calls an image provider and always leaves paid generation disabled.

If Product Truth is absent, the packet is `BLOCKED_MISSING_PRODUCT_TRUTH`. This is an intentional fail-closed state, not a successful production plan.


## Explicit generation approval gate

The plan approval and paid-generation approval are separate ledger events. `scripts/check_generation_gate.py` verifies the append-only hash chain, run ID, exact current plan SHA-256, latest decision per approval scope, a positive authorized call limit, and an explicit positive spend ceiling with ISO currency. It returns `READY_FOR_GENERATION` only when both exact-plan approvals are current. It never calls a provider. A changed plan hash invalidates previous approvals automatically. Provider-call counting/idempotency and actual generation remain a separate not-yet-implemented stage.


## Test execution policy

Direct pushes run a focused smoke suite for generation approval, decision packet construction, order staging, and manifest validation. Pull requests run the full regression suite. Documentation-only changes do not trigger CI; executable code, schemas, skills, fixtures, tests, dependencies, and workflow changes do. A release still requires full regression, semantic skill evaluations, and human inspection of actual rendered images. This keeps feedback fast without deleting regression coverage.


## First working output

The first deterministic local compositor is available: after staging an order and building its decision packet, run `python scripts/render_draft_gallery.py --run-root <external-run-directory>`. It creates three draft PNG previews in `08-previews/`, verifies the frozen plan/Product Truth/source-image hashes, and never modifies original assets or calls a paid provider. This is a working draft-output path, not yet an AI-scene generator or final approved Uzum gallery. See [First Working Version](docs/FIRST_WORKING_VERSION.md).
