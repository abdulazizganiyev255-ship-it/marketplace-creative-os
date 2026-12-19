# Image Asset Preflight

## Purpose
Validate an original product image before it enters the generation or compositing pipeline. This is an internal source-integrity gate, not a statement of Uzum's official upload requirements.

## Accepted source formats
- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)

The engine checks file signatures (magic bytes), filename extension agreement, decoder-reported format, full image decoding, dimensions, alpha/transparency, EXIF orientation, byte size, and SHA-256. Unsupported formats are rejected rather than silently converted.

## Default intake limits
- Maximum file size: 20 MiB
- Maximum pixel count: 40,000,000
- Minimum source dimension: 256 px on each side

These are configurable engineering guardrails for source quality and resource safety. They are not platform-specific listing constraints. A later export validator must use separately sourced and versioned official marketplace requirements.

## Original preservation
The engine opens source files read-only and does not resize, recompress, rotate, strip metadata, or rewrite them. EXIF orientation is used to report display-oriented dimensions only. The original file's SHA-256 and byte size are recorded. Any normalized/converted asset must be a separate derivative with its own lineage record; that transformation is outside this preflight utility.

## Run
```bash
python scripts/preflight_image_asset.py path/to/original-packshot.jpg
python scripts/preflight_image_asset.py path/to/original-packshot.png --max-bytes 10485760 --max-pixels 24000000
```

Exit code 0 means the file passed this intake policy. Exit code 2 means it was rejected. The JSON output includes the detected MIME type, decoded format, dimensions, EXIF orientation, alpha flag, byte size, and SHA-256.

## Current limitations
- Color profile validity and visual product correctness are not certified.
- A valid image can still be blurry, poorly lit, cropped, or depict the wrong product.
- No marketplace policy compliance is inferred.
- The tool reports image metadata; it does not add the image to the manifest or approve paid generation.
