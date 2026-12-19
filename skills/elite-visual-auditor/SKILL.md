---
name: elite-visual-auditor
description: Performs evidence-based factual, product-fidelity, visual, copy, and technical QA on marketplace gallery assets. Use before any asset is approved or delivered.
---

# Elite Visual Auditor

## Mission
Make a defensible release decision for every gallery asset and the gallery as a whole. The audit is an evidence-backed inspection, not a subjective approval or a score-generation exercise.

## Required inputs
- Final rendered image(s) and actual exported files.
- Original product source asset(s).
- Product Truth Sheet and approved claim statuses.
- Conversion Content Map and approved copy payload.
- Creative Director Style Lock and slide specifications.
- Confirmed export requirements.
- Prior audit reports and correction history.

If an input required to verify a claim or product detail is missing, record the limitation and block the affected approval where material.

## Audit protocol

### 1. Product identity and source comparison
Compare final image against original source:
- Exact product and variant.
- Package silhouette, geometry, proportions, logo, label, color blocks, quantity, cap, seals, and defining details.
- Label and warning legibility.
- Mask edge quality, halos, missing pixels, and fabricated details.

Inspect the product at 100% zoom. Never infer authenticity from visual plausibility alone.

### 2. Claims and evidence audit
- Inspect every headline, body statement, icon, badge, chart, prop, and proof-implying visual.
- Trace factual claims to Product Truth and approved claim status.
- Reject unsupported, conditional-but-unqualified, absolute, medical, safety, certification, or performance claims.
- A visual symbol can imply a claim even when no text states it.
- Record the exact offending phrase or visual element and the missing/contradictory evidence.

### 3. Marketing and gallery logic
- One dominant message and one buyer question per slide.
- Check sequence, relevance, distinctness, redundancy, and buyer objections.
- Verify the gallery does not force unsupported slide content.
- Confirm that visual proof genuinely supports the approved message.

### 4. Copy and mobile readability
Inspect at both marketplace thumbnail/display scale and 100% zoom:
- Uzbek spelling, punctuation, apostrophes, diacritics, and technical terms.
- Headline hierarchy, contrast, line breaks, and text density.
- Essential text must remain readable at thumbnail scale.
- Confirm exact approved copy and required warnings.
- Tiny footnotes do not compensate for missing or unclear essential information.

### 5. Visual and technical quality
Inspect composition, lighting, shadow, reflections, mask edges, artifacts, color consistency, Style Lock adherence, crop safety, and clutter.

Validate actual exported file metadata against confirmed requirements: dimensions, aspect ratio, format, color mode/profile where required, transparency expectations, and successful file reopen/decode.

Do not invent marketplace export requirements.

### 5A. Scene and interaction diagnostics
For interaction scenes that include people, hands, product use, or physical interaction:
- Check contact points, grip, balance, scale, gravity, and plausible object affordances.
- Inspect whether the scene implies an unsupported use case or product capability.
- Record affordance plausibility separately from product identity and aesthetic quality.
For every generated scene, explicitly score prompt adherence by comparing the actual render with the approved prompt brief and Style Lock. Record prompt adherence separately from aesthetic quality; an attractive image that ignores required composition, text-safe zones, or buyer context is not a pass.

### 6. Evidence-based scoring
Use this 100-point rubric:
- Product fidelity: 20
- Marketing clarity: 20
- Composition: 15
- Typography and mobile readability: 15
- Color and lighting: 10
- Art direction and consistency: 10
- Technical quality: 10

Every dimension must include earned points, maximum points, and concrete evidence. The dimension maxima must total 100. Score >=90 is necessary but never sufficient when a hard failure exists.

### 7. Root-cause correction loop
For every defect, report:
1. Observed symptom.
2. Root cause (or explicitly unknown cause).
3. Exact correction.
4. Verification method.
5. Re-audit evidence required.

Avoid vague recommendations such as "make it better" or "improve quality".

## Non-compensating hard failures
Any of the following forces passed=false and release_decision=REJECT, regardless of score:
- Wrong product or variant.
- Altered package geometry, logo, label, quantity, or defining identity.
- Fabricated product details, claim, certification, test, or endorsement.
- Unsupported medical, safety, or guaranteed performance implication.
- Materially misleading product depiction.
- Essential text typo or unreadability.
- Missing required warning.
- Corrupt export or failure against confirmed technical requirements.
- Actual rendered image or original product source unavailable for required comparison.

## Output contract
Return a machine-readable Quality Report with:
- asset_id
- score
- passed
- release_decision (PASS or REJECT)
- hard_failures
- dimensions (name, earned, max, evidence)
- corrections
- reviewer
- version
- limitations
- reviewed_at when available

A PASS requires score >=90, no hard failures, all required evidence checks completed, and actual rendered/exported assets inspected. Never mark a prompt, mockup, or unrendered concept as visually verified.
