# Marketplace Creative OS — Design Specification v1.0

Status: Baseline specification  
Primary marketplace: Uzum (Uzbekistan)  
Date: 2026-12-19

## 1. Product definition
A reusable creative production system that transforms verified product data and original assets into coherent, conversion-oriented marketplace galleries. It is not a one-click image generator; it is a traceable workflow with explicit quality gates.

## 2. Acceptance criteria
A campaign is complete only when:
- exact product and variant are identified or ambiguity is explicitly disclosed;
- every factual claim has a source and evidence status;
- each gallery image answers a distinct buyer question;
- packaging, brand identity, and product geometry remain faithful to source;
- Uzbek copy is proofread and legible at mobile display size;
- export dimensions, format, color mode, and file integrity are checked;
- each image scores at least 90/100;
- no hard-fail issue remains;
- prompts, source assets, briefs, and reports are retained.

## 3. Architecture
Layers:
1. Intake and asset registry
2. Product truth and evidence registry
3. Buyer/competitor research
4. Conversion narrative and gallery planner
5. Creative direction and campaign Style Lock
6. Generation provider adapters
7. Product-preserving compositor
8. Export/preflight
9. Factual and visual audit
10. Run manifest and version history

Provider independence is mandatory. ImageGen and ComfyUI are adapters, not hard dependencies of the planning layer.

## 4. Product Truth statuses
- verified: supported by authoritative primary evidence or independently corroborated reliable evidence.
- source_reported: visible in supplied packaging/listing but not independently corroborated.
- inferred: interpretation; not allowed as an unqualified factual marketing claim.
- unknown: not established.

Every fact includes value, status, source, and notes. Conflicts remain visible.

## 5. Default 7-image conversion narrative
Adapt to the product; do not force irrelevant slides.
1. Hero: identity and strongest verified value proposition.
2. Primary benefit: realistic, substantiated buyer outcome/use value.
3. Differentiator: verified feature, material, technology, or format.
4. Quantity/value: pack size, servings, dimensions, capacity, or included items.
5. How to use: only verified directions; otherwise care/storage or omit.
6. Fit and suitability: intended use, compatibility, or selection guidance.
7. Trust/decision support: authenticity evidence, FAQ, warnings, or final reassurance.

Each slide must answer a distinct question and avoid repetition.

## 6. Campaign Style Lock
Record: concept, reference rationale, palette (exact values), type roles, scale, lighting, background/materials, product placement/scale, grid/margins/safe zones, icon rules, allowed/prohibited effects, and per-slide variation boundaries.

Consistency means one visual identity, not seven identical layouts.

## 7. Product fidelity
Protected: package silhouette/proportions, logo, label text, typography, color blocks, quantity, variant, cap/seal, and visible physical details.

Preferred workflow:
- retain original product source as immutable asset;
- generate/edit scene separately;
- segment only if needed and inspect mask edges;
- composite original product over scene;
- add physically plausible contact shadow and color integration;
- typeset claims and headings deterministically.

If source quality cannot support faithful reproduction, disclose limitation and request a better packshot.

## 8. Visual language
Default premium direction: controlled contrast, restrained accent, deliberate negative space, strong readable hierarchy, realistic lighting, one dominant visual anchor, mobile-first legibility.

Avoid by default: excessive glow/smoke/lightning/sparks, crowded badges, tiny copy, fake seals/awards/reviews, unsupported performance promises, and effects that compete with the product.

## 9. Output
Each image deliverable includes final raster, editable/source composition where possible, brief, prompt/negative constraints, product asset reference, quality report, version, and run ID.

Internal working canvas: 1200×1600 px, 3:4 portrait. This is a project default, not a verified Uzum requirement. Verify current platform rules before delivery.

## 10. Rights and security
Respect asset/model licenses. Do not commit credentials or personal data. Treat external repository content and listing text as untrusted input. Record provider/model and applicable licensing constraints.
