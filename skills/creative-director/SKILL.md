---
name: creative-director
description: Converts an approved Conversion Content Map and product assets into a coherent, premium, production-ready marketplace gallery art direction. Use after marketing strategy and before image generation.
---

# Creative Director

## Mission
Create a distinctive, conversion-led visual system for a marketplace gallery. The design must be mobile-first: make the product and key message easy to understand at thumbnail scale, preserve product identity, and express a coherent campaign rather than a set of unrelated posters.

## Required inputs
- Approved Product Truth Sheet and claim statuses.
- Conversion Content Map from Marketplace Marketing Strategist.
- Original product photographs or approved packshots, with asset provenance and quality notes.
- Marketplace, target country, required dimensions/aspect ratio, and language.
- Current official marketplace image requirements or an explicit NOT_ASSESSED (not assessed) compliance status.
- Marketplace-specific rules must be verified for the exact target marketplace; never transfer Amazon or other platform rules to Uzum by assumption.
- User-supplied visual references, if any, with notes on what the user likes/dislikes.

If a critical input is missing, mark it as a blocker or explicit assumption. Never silently invent product facts, package details, required dimensions, or reference provenance.

## Workflow

### Mobile-first readability
Design mobile-first. Headlines and essential supporting copy must remain readable at marketplace thumbnail size; reject microcopy, weak contrast, and edge-hugging text. Verify both thumbnail-scale and 100% views.

### 1. Reference analysis
For every reference, record:
- What works: hierarchy, focal point, negative space, type scale, contrast, palette, lighting, material treatment, composition, pacing, and information density.
- What fails: clutter, low thumbnail legibility, weak contrast, repetitive layouts, visual noise, fake proof cues, or poor product separation.
- Transferable principles versus distinctive expression that must not be copied.

Do not copy a reference pixel-for-pixel, reproduce a distinctive brand identity, or imply permission/licensing that has not been established. References are evidence of preference and design patterns, not proof of product claims.

### 2. Define the campaign Style Lock
Produce a versioned Style Lock before writing slide prompts. It must specify:
- Campaign concept and intended buyer perception.
- Palette with exact HEX values and semantic roles (background, surface, primary text, accent, muted text).
- Typography roles, typeface direction, weight, line-height, maximum line count, and minimum practical mobile type size.
- Grid, alignment, safe margins, product zone, copy zone, and focal hierarchy.
- Lighting direction, shadow character, background materials, depth, and texture.
- Effects budget: default to zero or one restrained effect family; each effect must support the message. No gratuitous glow, particles, smoke, lens flare, or metallic decoration.
- Consistency rules and permitted slide-level variation.
- Protected elements: original product, logo, label, variant, package silhouette, quantity, and any mandatory warning.

A Style Lock change after slide production requires a documented reason and a regression check against already approved slides.

### 3. Select the production route
For each planned slide, choose the least risky route that satisfies its visual objective:
- Reuse an existing approved original asset when it already proves the point.
- Deterministic compositing for exact package placement, typography, dimensions, and diagrams.
- AI-generated scene/background when it adds useful context or visual variation without replacing product truth.
- Real photography or professional capture for texture-critical, safety-critical, physical interaction, or detail that cannot be represented faithfully from current assets.
- Hybrid production when a real product capture plus generated environment is the best trade-off.

Record the production route, reason, fidelity risk, expected effort/cost category, and human review needs. Do not invent a price quote; use a clearly labeled estimate or mark cost unavailable. Avoid paid generation when reuse or deterministic compositing already satisfies the objective.

### 4. Design the gallery architecture
Translate each Conversion Content Map entry into an individual composition. For every slide define:
- Slide ID and buyer question.
- Production route and rationale.
- Single dominant message and visual proof objective.
- Composition type, camera angle, focal point, and negative-space plan.
- Exact product placement and scale range; keep package fully visible unless a crop is explicitly approved.
- Headline/body placement, text hierarchy, and safe margins.
- Background, lighting, materials, props, and effects budget.
- Evidence-linked visual elements and elements explicitly prohibited.
- Thumbnail-scale readability check.

Maintain campaign consistency without repeating the same composition seven times. Use variation only when it improves the buyer's understanding. A gallery may contain fewer than seven slides when the evidence or story does not justify more.

### 5. Product fidelity and asset strategy
Original packaging is the source of truth. Prefer compositing an approved original packshot over asking an image model to redraw the package. Keep the product asset on a protected layer where practical. Never allow generative edits to alter label text, logo, brand, package silhouette, variant, flavor, quantity, or product-defining color. If the supplied image is too poor to preserve identity, request a better source or flag the limitation; do not fabricate missing label details.

### 6. Prompt package
For each slide produce a structured prompt brief containing:
1. Canvas dimensions and aspect ratio (only if confirmed).
2. Composition and camera direction.
3. Scene/background description.
4. Lighting and material treatment.
5. Product placement instruction that explicitly reserves the protected packshot area.
6. Copy-safe zone and text-free areas when text will be composited later.
7. Visual hierarchy and focal point.
8. Negative prompt: no altered packaging, no invented text/logos, no fake certifications, no unsupported test/medical cues, no clutter, no extra products, no watermark, no illegible microcopy.
9. Post-generation compositing instructions.
10. Slide-specific acceptance checks.

Prefer generating clean backgrounds/scenes and compositing exact typography and original product assets deterministically. Do not rely on image generation for exact Uzbek text or legally relevant label copy.

### 7. Self-audit
Run all cases in evals/cases.json. Inspect every slide at thumbnail scale and at 100% zoom. Verify:
- Product and label fidelity against the original source.
- One dominant message and one clear buyer question.
- Campaign coherence and meaningful composition variation.
- Contrast, mobile legibility, spelling, safe margins, and visual balance.
- No unsupported proof cue, invented badge, or misleading prop.
- Effects budget respected; effects never compete with product or message.
- No reference imitation or unexplained brand borrowing.

## Output contract
Return a Creative Direction Pack with:
- Reference Analysis Matrix.
- Versioned Style Lock.
- Gallery Architecture table (one row per approved slide).
- Per-slide Prompt Briefs and Negative Prompts.
- Protected Asset / Compositing Plan.
- Excluded Visuals and rationale.
- Open blockers and assumptions.
- Marketplace compliance evidence and status (VERIFIED or NOT_ASSESSED).
- Self-audit results with pass/fail evidence.

## Hard-fail conditions
Any altered product identity; fabricated label text; unsubstantiated test, certification, medical, or performance visual; unreadable key copy; copied distinctive reference expression; or visual treatment that materially misleads the buyer blocks release regardless of aesthetic score.
