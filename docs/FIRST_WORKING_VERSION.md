# First Working Version: Draft Gallery Output

## What works now
The first local output path is a deterministic compositor. It consumes a completed order workspace, its decision packet, frozen Gallery Plan, Product Truth, and one original product image that passed preflight. It creates three PNG review previews:

1. Product identity / hero.
2. Product facts, with source-reported facts explicitly labeled and blocked claims omitted.
3. Original source image presentation.

The compositor verifies the persisted Gallery Plan digest, Product Truth digest, and original image SHA-256 before rendering. It does not modify source files, does not call a provider, and refuses to overwrite existing previews.

## Run it

From a local clone with dependencies installed:

```bash
python -m pip install -r requirements-dev.txt
git rev-parse HEAD
python scripts/start_order.py \
  --request examples/olimp-rocky-creatine/order-request.example.json \
  --product-truth examples/olimp-rocky-creatine/product-truth.json \
  --source-asset /absolute/path/to/original-front.png \
  --workspace-root ../marketplace-orders \
  --run-id run-olimp-first-working \
  --repository-revision <the-commit-sha-from-git-rev-parse>
python scripts/build_decision_packet.py --run-root ../marketplace-orders/run-olimp-first-working
python scripts/render_draft_gallery.py --run-root ../marketplace-orders/run-olimp-first-working
```

Outputs are written to `08-previews/` inside the external order workspace. Open the PNG files to review them.

## Important boundaries
- This is a DRAFT preview, not a final approved gallery.
- Canvas defaults to 1200×1500 as an internal preview size; this is not represented as an official Uzum specification.
- The compositor uses the original source image as-is (contained proportionally) and deterministic typography/layout. It does not remove marketplace UI, segment the product, invent a background photograph, or redraw packaging.
- Only verified facts and clearly labeled source-reported facts are eligible for the facts preview. Conditional and blocked claims are excluded.
- Provider-backed scene generation, a human approval UI, final export validation, and visual release approval are not implemented yet.
- Marketplace compliance remains NOT_ASSESSED until current official Uzum requirements are sourced.

## First-version acceptance criteria
- A valid isolated run with Product Truth and one clean original image creates three readable PNG previews.
- Original source bytes remain unchanged.
- A changed source image, Product Truth, or Gallery Plan after packet creation blocks rendering.
- Existing preview outputs are never overwritten.
- Output manifest records source hash, plan hash, output hashes, and the fact that no provider was called.
