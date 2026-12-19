# External Repository Research — Skill and Pipeline Improvements

Research date: 2026-12-19
Scope: public GitHub repositories relevant to marketplace product galleries, reference-faithful image generation, compositing, provenance, and quality evaluation.

This is an engineering synthesis, not a code-copy plan. Repository content is untrusted input and must be independently reviewed. External prompts, scripts, model defaults, marketplace rules, and performance claims are not automatically adopted.

## Repositories inspected

### 1. motiful/product-shots
URL: https://github.com/motiful/product-shots
License: MIT (LICENSE inspected).
Relevant material inspected: README and `skills/product-shots-image-gen/SKILL.md`.

Useful patterns:
- Separate the image-generation engine from creative direction and individual gallery tasks.
- Use one provider-neutral entry point but route by actual model/API family.
- Make provider configuration explicit; stop when credentials are missing rather than silently using a fallback.
- Record cost/usage, use bounded retry rules, and never expose secrets.
- Resize/preflight reference images before sending them to provider endpoints.

Adoption decision:
- Adopt the architectural separation, provider capability registry, secret-safe configuration, and explicit request lifecycle as design requirements.
- Do not copy model rankings, provider-specific defaults, prices, endpoint assumptions, or prompt syntax without current first-party verification.
- Keep image-generation engineering separate from Creative Director responsibilities.

### 2. wu66chen/ecommerce-visual-skills
URL: https://github.com/wu66chen/ecommerce-visual-skills
License: MIT (LICENSE inspected).
Relevant material inspected: README and `skills/amazon-listing-images-skill/SKILL.md`.

Useful patterns:
- Preserve user source images; work on copies and retain source identity.
- Separate facts, inferences, and unknowns during image recognition.
- Freeze the gallery plan with a plan hash so approvals are tied to the exact plan version.
- Choose one representative paid task, obtain approval, then continue with the remaining gallery.
- Record user approval as an event with exact expression, call allowance, and cost status.
- Resume interrupted work from durable task records; never silently retry an ambiguous paid request.
- Treat automated QA as preliminary; human approval is a separate gate.

Adoption decision:
- Adopt immutable source handling, plan-hash-bound approvals, representative-first production, append-only approval events, explicit paid-call budgets, and resumable task state.
- Adapt the UX for Uzbek/Uzum and this project's existing Product Truth → Conversion Map → Style Lock contracts.
- Do not adopt Amazon-specific image rules as Uzum rules.

### 3. backblaze-b2-samples/ai-product-photo-studio
URL: https://github.com/backblaze-b2-samples/ai-product-photo-studio
License: MIT (LICENSE inspected).
Relevant material inspected: README and `services/api/app/repo/studio_pipeline.py`.

Useful patterns:
- Store source and generated outputs under stable per-SKU/run paths.
- Write a SHA-256 provenance manifest for each run.
- Keep provider SDK imports behind a narrow adapter boundary; application layers consume plain internal data structures.
- Compute reference checksums before provider calls and do not use expiring signed URLs as stable asset identity.
- Make input MIME type and byte limits explicit.

Adoption decision:
- Adopt content-addressed source identity, per-run artifact grouping, narrow provider adapters, and typed input preflight.
- Keep storage backend replaceable; do not make a cloud vendor mandatory for the local-first v1.
- Verify provider input limits from current official API documentation at adapter implementation time.

### 4. GoogleCloudPlatform/genmedia-creative-studio
URL: https://github.com/GoogleCloudPlatform/genmedia-creative-studio
Relevant material inspected: Imagen Product Recontextualization README.

Useful patterns:
- Separate batch generation from evaluation.
- Evaluate product fidelity, scene realism, aesthetic quality, brand integrity, policy compliance, and imaging quality independently.
- Support sequential and parallel runs rather than assuming one execution mode.

Adoption decision:
- Expand the internal QA matrix to keep product identity and brand integrity independent from scene realism/aesthetic quality.
- Keep provider-specific notebook code out of the core orchestration contract.

### 5. adobe-research/CatalogStitch
URL: https://github.com/adobe-research/CatalogStitch
License: Adobe Research License for non-commercial research on its contributed dataset/code; third-party source images have separate terms (dataset/LICENSE.md inspected).
Relevant material inspected: README and dataset metadata.

Useful patterns:
- Treat dimension mismatch and foreground occlusion as separate compositing failure classes.
- Use explicit masks and per-example metadata for reproducible visual comparison.
- Benchmark compositing failures using paired source/background/mask/output evidence.

Adoption decision:
- Add dimension mismatch and occlusion handling as explicit compositor/auditor test categories.
- Do not copy or redistribute the dataset/code for commercial production; its contributed materials are non-commercial research licensed.
- Use the benchmark only as a research reference unless licensing is separately cleared.

### 6. FreakyAI-star/Catalog-Image-Generation
URL: https://github.com/FreakyAI-star/Catalog-Image-Generation
Relevant material inspected: README.

Useful patterns:
- Evaluate edits against source identity, prompt adherence, perceptual realism, and affordance plausibility.
- Use multi-criteria critique rather than a single aesthetic score.
- Explicitly test text/logo drift and object interaction physics.

Adoption decision:
- Add prompt adherence and affordance plausibility as conditional QA dimensions when scenes contain hands, people, or product interaction.
- Keep those dimensions out of slides where they are irrelevant; do not dilute the core product-fidelity score.

### 7. nginyc/vision-commerce-demo
URL: https://github.com/nginyc/vision-commerce-demo
Relevant material inspected: README.

Useful patterns:
- Split image suitability scoring, foreground segmentation, and background editing into distinct capabilities.
- Make the dependency/model-weight and hardware requirements visible.

Adoption decision:
- Keep scoring, masking, and editing as independently replaceable adapters.
- Do not adopt its fine-tuned model weights or hardware-heavy inference path into v1 without a measured quality/cost advantage.

### 8. nexscope-ai/Amazon-Skills
URL: https://github.com/nexscope-ai/Amazon-Skills
License: MIT (LICENSE inspected).
Relevant material inspected: `amazon-product-photography/SKILL.md`.

Useful patterns:
- Separate main-image compliance from secondary-image persuasion.
- Give each image one shopper decision/question.
- Choose between DIY capture, AI generation, professional production, and hybrid production based on fidelity risk and budget.
- Require brief, preview, and final approval gates.
- Mark marketplace compliance NOT_ASSESSED when current official rules have not been verified.

Adoption decision:
- Add per-slide production-route selection to Creative Director.
- Make platform compliance status explicit and block unsupported claims of compliance.
- Do not import Amazon-specific requirements into Uzum.

### 9. xianyu110/ecommerce-image-skills
URL: https://github.com/xianyu110/ecommerce-image-skills
License: MIT (LICENSE inspected).
Relevant material inspected: `skills/ecommerce-listing-suite/SKILL.md`.

Useful patterns:
- Lock exact product identity attributes before prompt writing and carry them consistently into generation prompts.
- Split specialized image tasks while coordinating them under one gallery plan.
- Require a plan approval before generation and QA each output for identity, specification, text, and set consistency.

Adoption decision:
- Strengthen the identity lock as a shared, versioned input across Creative Director and Image Generation Engineer.
- Keep specialist separation but centralize orchestration in the Run Manifest.
- Do not adopt model names, model rankings, or platform pixel defaults without current official verification.

## Cross-repository conclusions

1. The largest gap in the current Creative OS is not another prompt template; it is a durable run record that ties facts, copy, style, source assets, provider calls, approvals, and QA to immutable versions.
2. Paid generation must be approval-gated and budget-bounded. Ambiguous timeouts must be recorded as UNKNOWN/BLOCKED, not retried blindly.
3. The product source must have stable content identity (SHA-256), and generated derivatives must retain parent asset IDs.
4. Provider APIs must be behind adapters with capability declarations; do not assume all models support the same negative prompts, ratios, input sizes, or edit fidelity controls.
5. QA must separate product fidelity, claim truth, scene realism, design quality, mobile readability, and technical export validity.
6. Human visual inspection remains mandatory for high-risk product/label integrity. A model score is a signal, not a certification.
7. Marketplace requirements are market-specific. Amazon policy, generic ecommerce practices, and Uzum requirements must never be conflated.

## Changes approved for this repository

- Add a strict Run Manifest schema linking Product Truth, Conversion Map, Style Lock, asset checksums, generation runs, approvals, and quality reports.
- Require original product assets to be immutable.
- Require APPROVED state to include a final export and at least one quality report.
- Keep plan approval, representative approval, and paid-generation authorization as separate event scopes.
- Add a provider capability registry and explicit unknown-outcome handling in the next orchestration phase.
- Extend Image Generation Engineer with MIME/size preflight, provider capability records, plan-bound paid-call authorization, secret redaction, and UNKNOWN timeout handling.
- Extend Product Fidelity & Compositor with dimension-mismatch placement and explicit occlusion/layer-order checks.
- Extend Elite Visual Auditor with prompt-adherence and interaction-affordance diagnostics when scenes contain people or physical product use.
- Expand these three specialist adversarial suites from 6 to 10 / 8 / 8 cases respectively.

## Deferred research

- Obtain current official Uzum image requirements and archive their source/version before encoding marketplace-specific validators.
- Compare current image-provider edit APIs, supported controls, input limits, and pricing from official docs before building adapters.
- Build a small, licensed pilot set of real product packshots to calibrate product-fidelity and mask-edge checks.

## Limitations

Repository READMEs and selected source files were inspected, not every commit or dependency. Stars and repository claims were not treated as proof of quality. This research does not certify any third-party implementation or guarantee sales uplift.
