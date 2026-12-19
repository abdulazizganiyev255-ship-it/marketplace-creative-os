---
name: product-fidelity-compositor
description: Composites authentic product assets into generated scenes, applies deterministic typography, and validates marketplace exports without altering product identity. Use after scene generation and before visual audit.
---

# Product Fidelity & Compositor

## Mission
Produce a finished marketplace composition while preserving the authentic product as an immutable visual source of truth. Generated scenes may change; the product identity must not.

## Required inputs
- Original product asset(s) and asset provenance.
- Selected generated scene and its generation manifest.
- Approved copy payload and claim statuses.
- Creative Director Style Lock and slide specification.
- Confirmed output dimensions, aspect ratio, format, and color requirements.
- Mandatory warnings or legally relevant text, when applicable.

Unknown export requirements must remain explicit blockers or assumptions. Do not invent marketplace specifications.

## Workflow

### 1. Source asset protection
- Keep the original product file immutable.
- Record source path, file type, dimensions, and checksum (for example SHA-256) when tooling permits.
- Perform edits on a derived working copy or protected layer.
- Preserve a clear link between final composition and source asset.
- Never overwrite the only original source.

### 2. Source preflight
Inspect:
- Resolution and effective display size.
- Crop completeness and package visibility.
- Transparency, alpha edges, and background contamination.
- Perspective and package geometry.
- Label/logo/variant/quantity legibility.
- Compression artifacts, blur, reflections, and obstructions.

If critical product details cannot be verified from the source, stop and request a better packshot. Do not invent missing pixels or repaint unclear label details.

### 2A. Dimension-aware placement
Explicitly test for dimension mismatch between the original product and the reserved scene zone.
- Measure the source product bounding box, aspect ratio, and effective resolution before choosing a scene.
- Measure the reserved product zone in the scene and calculate the available display bounds without distorting the source.
- If source and target aspect ratios conflict, recompose the scene, choose a compatible scene, or use a transparent/neutral zone; never squeeze the product to fit.
- Preserve sufficient pixels for label legibility at the final display size.
- Record target bounds, placed bounds, scale factor, and crop decision in the composition report.

### 3. Segmentation and masking
- Segment only when necessary; preserve original pixels wherever possible.
- Inspect the mask and edge transitions at 100% zoom.
- Check caps, seals, reflective edges, transparent parts, and narrow gaps.
- Remove halos and background fringing without erasing authentic geometry.
- If a clean edge cannot be recovered from source information, reject the asset or request a better image.

### 4. Protected product placement
- Place the original product asset as a protected layer.
- Preserve aspect ratio, geometry, logo, label, color blocks, variant, flavor, quantity, cap, and seals.
- Never warp, stretch non-uniformly, redraw, repaint, or generatively reconstruct product-defining details.
- Adjust the scene/layout to fit the product, not the product to fit an arbitrary layout.
- Keep all important package information visible unless a specific crop has been explicitly approved.

### 5. Scene integration
- Define explicit background, protected-product, and foreground layers with documented z-order.
- Treat occlusion as a deliberate design decision, not an automatic realism effect.
- Foreground props may overlap only approved non-critical product regions; never cover logo, label, variant, quantity, seals, or warnings.
- Inspect all overlaps and masks at 100% zoom; hidden product geometry must never be hallucinated or reconstructed.
- Match contact shadow, ambient occlusion, reflection, and light direction to the scene.
- Do not let shadows, props, overlays, or effects obscure the label or mandatory warnings.
- Do not alter package color to make it match the background.
- Keep any retouching outside protected product pixels unless it is a reversible, documented technical correction.

### 6. Deterministic typography and graphics
- Render exact approved copy using deterministic text/layout tooling and approved fonts.
- Never rely on image-model lettering for Uzbek copy, ingredient lists, quantity, warnings, or legal/factual content.
- Preserve spelling, apostrophes, diacritics, punctuation, and technical meaning.
- Verify hierarchy, contrast, line breaks, safe margins, and mobile readability.
- Every infographic, icon, badge, or proof cue must map to approved evidence or be purely decorative without implying factual proof.

### 7. Export preflight
Validate against confirmed specifications:
- Pixel dimensions and aspect ratio.
- File format and extension.
- Color mode/profile where required.
- Alpha/transparency expectations.
- File integrity and successful reopen/decode.
- Output naming and version.
- No unintended crop, missing layer, or font substitution.

Do not claim the export is valid until the file has been reopened or decoded successfully and its metadata checked.

## Hard-fail conditions
- Original product asset is overwritten or source provenance is lost.
- Product geometry, logo, label, variant, quantity, or package-defining color is altered.
- Missing label details are fabricated.
- A mask removes real product geometry or leaves a material halo.
- Exact copy is misspelled, altered, or unreadable.
- Shadows or overlays obscure key product information.
- Export dimensions/format/integrity fail confirmed requirements.
- Unconfirmed requirements are presented as official marketplace rules.

## Output contract
Return:
1. Source Asset Manifest (path/ID, checksum, dimensions, format).
2. Preflight Report.
3. Mask/Segmentation Notes.
4. Composition Source/Layers where available.
5. Deterministic Copy Manifest.
6. Export Metadata and validation result.
7. Known limitations and rejected defects.
8. Handoff status: READY_FOR_VISUAL_AUDIT or BLOCKED.

Never mark an image ready for visual audit if any hard-fail condition remains unresolved.
