# Approval Event Ledger

## Decision
Approval history is stored in an append-only JSONL ledger, separate from the run-manifest snapshot. The ledger is the audit record; a future manifest projection may summarize it but must never rewrite it.

## Event contract
Each line is one `approval.recorded` event validated by `schemas/run-event.schema.json`. Events carry a unique event ID, run ID, timestamp, actor, approval ID, scope, decision, exact frozen Gallery Plan SHA-256, evidence, `previous_event_hash`, and `event_hash`. The first predecessor is 64 zeroes; each next predecessor equals the preceding event's digest. The digest is SHA-256 over canonical sorted-key JSON excluding only `event_hash`. Paid-generation approval additionally requires a positive call limit. Spend ceilings are recorded only when explicitly authorized; actual provider charges are never inferred.

## Safety behavior
- CLI reads the frozen Gallery Plan file and calculates SHA-256 locally; callers cannot supply an arbitrary digest.
- Duplicate event IDs and approval IDs are rejected.
- Existing logs are fully parsed and schema-validated before append. Corruption, blank lines, duplicate historical IDs, mixed run IDs, hash-chain breaks, event tampering, or incomplete final lines fail closed.
- Appends are serialized with an OS-level lock, written as one JSONL record, and flushed with `fsync`.
- Existing bytes are never rewritten.
- Each ledger belongs to exactly one `run_id`; use a separate ledger per order/run.
- The hash chain detects tampering unless an attacker can rewrite the entire chain. It is not a digital signature or a substitute for protected storage and access controls.
- Pre-chain legacy ledgers are intentionally rejected by the new writer. Back them up and migrate explicitly; never silently append new chain records to a legacy ledger.
- The ledger does not mutate the manifest; projection is a separate read-only operation.

## CLI
```bash
python scripts/append_run_event.py \
  --ledger runs/run-demo/approval-events.jsonl \
  --run-id run-demo --event-id evt-0001 --approval-id apr-0001 \
  --actor operator --scope paid_generation --decision APPROVED \
  --gallery-plan runs/run-demo/gallery-plan.json \
  --authorized-call-limit 2 \
  --evidence "Approved exact frozen plan and two paid calls"
```

Never reuse IDs. A changed plan requires a new approval event against the new hash; earlier events remain immutable.
