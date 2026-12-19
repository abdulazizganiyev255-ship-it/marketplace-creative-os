# Operating Model: Immutable Production Standard, Isolated Order Runs

## Core architecture decision

The Git repository is the versioned production standard. A customer order is a separate run workspace and must never modify the repository.

- Repository files (skills, schemas, scripts, tests, standards) are read-only during order execution. The production runner must mount the pinned repository snapshot read-only at the OS/container level; the workspace initializer alone does not enforce filesystem permissions.
- Every order pins an exact Git commit SHA. A run never follows a moving branch such as `main`.
- The runtime executes from that pinned, read-only snapshot and writes only to the external run workspace. It must not run package installs, formatters, generators, caches, or temporary-file writers against the pinned repository.
- Run-specific inputs, research, approvals, original assets, generated candidates, composites, QA evidence, exports, and logs live outside the repository.
- A run is append-only where audit history is concerned. Revisions create new artifacts and lineage; they do not overwrite source assets or prior approvals.
- Repository updates happen only through a separate, explicitly approved engineering/release workflow with tests and a new version/commit.

## Order lifecycle

1. **Intake** — capture the request, product identifiers, variants, deliverables, language, dimensions requested by the customer, deadline, and budget.
2. **Evidence** — inspect original packaging, label, product photos, claims, and available authoritative product information. Mark unknowns; do not invent claims.
3. **Product Truth** — freeze verified facts, variants, warnings, quantities, and prohibited changes.
4. **Marketing** — map buyer questions, benefits, objections, and evidence-backed claims.
5. **Creative Plan** — create slide-by-slide objectives, content, composition, production route, and visual system.
6. **Human approval gate** — show the plan and representative composition. No paid generation before explicit approval bound to the frozen plan hash and call/spend limits.
7. **Production** — generate only approved candidates, preserve original source, and record provider/model/request metadata. An ambiguous timeout becomes UNKNOWN; do not retry blindly.
8. **Composition and QA** — composite without distorting product geometry or changing package text; audit factual fidelity and visual quality separately.
9. **Release approval** — user reviews actual final exports. Only then mark the run approved/released.

## Human interaction contract

The assistant must return a decision packet before generation:
- what it understood from the order;
- verified product facts and unresolved questions;
- proposed gallery structure and the buyer question each slide answers;
- visual direction and production route;
- risks, assumptions, unsupported claims excluded;
- expected number of paid calls and cost status (known / estimate / unavailable);
- exact approval scope and frozen plan digest.

The assistant must wait for an explicit approval. Silence, ambiguous wording, or approval of an earlier plan is not authorization. Any plan change invalidates prior plan-bound approvals. Plan approval and paid-generation authorization are distinct ledger events; `scripts/check_generation_gate.py` verifies both against the exact current plan digest before the system may transition to generation-ready. The gate does not call a provider.

## Workspace initialization

Start an order with one command:

```bash
python scripts/start_order.py \
  --request examples/olimp-rocky-creatine/order-request.example.json \
  --product-truth examples/olimp-rocky-creatine/product-truth.json \
  --source-asset /path/to/original-front.jpg \
  --workspace-root ../marketplace-orders \
  --run-id run-order-0001 \
  --repository-revision <40-character-git-commit-sha>
```

Repeat `--source-asset` for every original product image. The command preserves the submitted request bytes, validates the intake and Product Truth, checks product identity, copies images without editing them, rechecks their SHA-256 after copying, and refuses repository-internal paths, symlinks, case-insensitive filename collisions, unavailable Git commits, and run overwrites. The lower-level `create_run_workspace.py` remains available for manual runs.

## Deterministic decision packet

The first executable vertical slice is available:

- Put the order JSON at `01-intake/order-request.json` using `schemas/order-intake.schema.json`.
- Put the Product Truth Sheet at `03-product-truth/product-truth.json`.
- Run `python scripts/build_decision_packet.py --run-root <external-run-directory>`.
- Inspect `05-creative-plan/decision-packet.json` and `draft-gallery-plan.json`.
- The tool blocks missing/invalid Product Truth, checks exact order/product identity, preflights all listed source images, preserves unknown and conditional claims, binds the draft plan to intake/Product Truth/image SHA-256 digests, refuses symlinked inputs and artifact overwrites, and never authorizes paid generation.

## Approval gate command

After the user reviews the draft plan, record a `plan` approval and a separate `paid_generation` approval with `scripts/append_run_event.py`. Both events must bind to the exact same plan file. Check the gate with:

```bash
python scripts/check_generation_gate.py \\
  --gallery-plan <run>/05-creative-plan/draft-gallery-plan.json \\
  --ledger <run>/06-approvals/events.jsonl \\
  --run-id <run-id>
```

The paid-generation event must include both a positive call limit and an explicit positive spend ceiling with currency. Only the result `READY_FOR_GENERATION` opens the logical gate. This is not yet a provider executor or a hard OS-level enforcement boundary; provider adapters must call this gate before any paid request.

## Current implementation boundary

The workspace initializer enforces directory separation and commit pinning, but it is not yet the full order orchestrator. Human approval UI, provider adapters, generation execution, deterministic composition, semantic skill evaluations, and final visual QA remain future implementation gates. Do not represent this repository as a production-ready one-click image factory yet.
