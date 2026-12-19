# Provider Capability Registry

## Purpose
The registry is the only source of truth for provider/model controls used by generation adapters. It prevents unsupported parameters and assumed behavior from reaching paid APIs.

## Contract
- Every model record is versioned by model ID/version and carries an official documentation URL plus the timestamp when that source was checked.
- Every capability is explicit. Use `SUPPORTED`, `UNSUPPORTED`, or `UNKNOWN`; never interpret missing documentation as support.
- Reference-image constraints include MIME types, count, byte limit, and maximum dimensions. Unknown limits remain null.
- Request semantics distinguish request IDs, idempotency, status lookup, timeout outcomes, and retry policy.
- Pricing is documented with its source and unit, explicitly unavailable, or unknown. Estimated costs must not be written as actual charges.
- The schema rejects undeclared fields, including accidental credentials. Secrets belong only in the runtime secret store and must never enter this registry.

## Current state
The checked-in example intentionally has an empty provider list. No provider or model has yet been selected and verified against current official documentation. This is safer than publishing guessed capability data.

## Validation
```bash
python scripts/validate_provider_registry.py examples/provider-capability-registry.example.json
```

A valid registry does not authorize a paid call. Generation still requires the separate plan-bound approval gate, call limit, and spend ceiling.
