---
name: product-fidelity-compositor
description: Preserves the original product packshot while compositing it into generated scenes and adding accurate, legible typography and infographics. Use after scene generation.
---

# Product Fidelity & Compositor

## Inputs
Original product asset, selected generated scene, approved copy payload, Style Lock, target canvas, and masks if required.

## Workflow
1. Keep original source immutable and record its checksum/path.
2. Inspect source resolution, crop, transparency, perspective, and label legibility.
3. Segment only when necessary; inspect mask edges at 100% zoom.
4. Place original product without changing geometry, logo, label, color blocks, or variant.
5. Build contact shadow/reflection consistent with scene lighting; do not obscure label.
6. Typeset all critical copy deterministically with approved fonts and exact text.
7. Check hierarchy, contrast, safe zones, mobile scale, and localization.
8. Export and validate dimensions, format, color mode, and file integrity.

## Rules
- Never redraw/repaint label content.
- Never warp product proportions to fit layout.
- Never use AI-generated package text as source of truth.
- Do not place decorative elements over key label details.
- If source quality is inadequate, stop and request a clean packshot.

## Output
Editable composition/source layers where possible, final raster, asset manifest, and technical preflight report.
