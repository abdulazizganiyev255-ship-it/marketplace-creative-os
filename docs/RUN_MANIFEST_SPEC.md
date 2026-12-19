# Run Manifest Specification v1.0

## Purpose
The run manifest is the durable index for one product-gallery production run. It binds source facts, approved marketing content, design decisions, image assets, provider calls, approvals, and QA evidence to stable identifiers and SHA-256 digests.

The manifest stores references and provenance; it does not duplicate large image binaries or replace the specialist documents.

## Required bundle
- `product_truth`: approved/current Product Truth Sheet reference.
- `conversion_map`: buyer-question and claim-evidence narrative.
- `style_lock`: Creative Director's versioned visual system.
- `gallery_plan`: frozen gallery task plan; its SHA-256 digest binds approvals to the exact plan version.
- `assets`: original product source, references, generated scenes, working composites, final exports, and audit evidence. Image assets may carry a structured `preflight` record containing decoder-confirmed format, dimensions, EXIF orientation, alpha state, byte size, and SHA-256.
- `generation_runs`: provider/model, prompt digest, input asset IDs, status, output IDs, cost when known, request ID and timestamps.
- `approvals`: append-only approval events with scope and evidence.
- `quality_reports`: report references supporting the release decision.

## State semantics
- `BLOCKED`: required input, evidence, approval, or prior gate is missing/failed.
- `READY_FOR_GENERATION`: truth, conversion map, style lock, source asset preflight, and generation plan are complete; required plan and paid-call approvals are recorded.
- `READY_FOR_COMPOSITING`: one or more generation runs succeeded and produced registered assets; unknown/failed calls remain explicit.
- `READY_FOR_AUDIT`: final composite/export assets exist and technical preflight has passed.
- `APPROVED`: final export exists and at least one QA report is attached. The report itself must pass its own schema and hard-fail rules.
- `REJECTED`: release has been rejected and at least one rejection reason is recorded.

State transitions are monotonic within a run except an explicit revision creates a new run or a new versioned artifact. Do not overwrite prior approvals or assets. A changed plan invalidates approval for the old plan hash.

## Integrity invariants
1. Every run ready for generation contains an immutable original product asset with a SHA-256 digest. When an asset has a `preflight` record, its hash, byte size, MIME type, and dimensions must agree with the asset record; `--verify-files` re-decodes the source and compares all recorded image metadata against the actual bytes.
2. Plan and paid-generation approvals include the exact gallery-plan SHA-256; paid authorization includes a positive call limit.
3. Every derivative records its parent asset IDs.
4. Prompt text and negative constraints are versioned by digest.
5. A provider timeout with unknown outcome is recorded as `UNKNOWN`; no automatic duplicate paid request.
6. Cost can be null only when genuinely unavailable; never fabricate an estimate as an actual charge.
7. APPROVED requires a final export, QA report, and explicit release approval; a high score cannot override a hard failure.
8. The manifest schema does not encode marketplace dimensions until current Uzum requirements have been independently verified.

Legacy v1.0 assets without a `preflight` object remain schema-compatible. New original image intake should persist the output fields from `preflight_image_asset.py` under `assets[].preflight`. A changed source image requires a new asset identity and updated approval/review workflow; do not silently refresh the recorded hash.

## Path conventions
Use stable, relative, project-root paths. Suggested layout:

```text
runs/<run_id>/
  run-manifest.json
  product-truth.json
  conversion-map.json
  style-lock.json
  briefs/
  prompts/
  assets/original/
  assets/generated/
  assets/composites/
  exports/
  qa/
```

## Versioning
- Schema changes that break compatibility require a new schema version.
- Artifact edits produce a new version and new digest.
- Keep prior manifest snapshots or an append-only event log; never silently rewrite history.
