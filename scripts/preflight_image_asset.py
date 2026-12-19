#!/usr/bin/env python3
"""Validate an original product image without modifying its bytes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import warnings
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps, UnidentifiedImageError


class ImagePreflightError(ValueError):
    """Raised when an image asset fails intake validation."""


SIGNATURES = {
    "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    "image/webp": lambda data: len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
}
EXPECTED_FORMATS = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WEBP",
}


def _detect_mime(header: bytes) -> str:
    for mime, matcher in SIGNATURES.items():
        if matcher(header):
            return mime
    raise ImagePreflightError("unsupported or unrecognized image signature; allowed: JPEG, PNG, WebP")


def inspect_image(
    path: Path,
    *,
    max_bytes: int = 20 * 1024 * 1024,
    max_pixels: int = 40_000_000,
    min_dimension: int = 256,
) -> dict[str, Any]:
    path = Path(path)
    try:
        metadata = path.lstat()
    except OSError as exc:
        raise ImagePreflightError(f"cannot stat source image: {exc}") from exc
    if stat.S_ISLNK(metadata.st_mode):
        raise ImagePreflightError("symbolic-link inputs are not accepted; provide the original file")
    if not stat.S_ISREG(metadata.st_mode):
        raise ImagePreflightError("source asset must be a regular file")
    if metadata.st_size <= 0:
        raise ImagePreflightError("source image is empty")
    if metadata.st_size > max_bytes:
        raise ImagePreflightError(f"file exceeds byte limit ({metadata.st_size} > {max_bytes})")

    try:
        with path.open("rb") as handle:
            header = handle.read(16)
        mime_type = _detect_mime(header)
        expected_extension = {"image/jpeg": {".jpg", ".jpeg"}, "image/png": {".png"}, "image/webp": {".webp"}}[mime_type]
        if path.suffix.lower() not in expected_extension:
            raise ImagePreflightError(f"file extension {path.suffix!r} disagrees with detected type {mime_type}")

        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as probe:
                image_format = probe.format
                if image_format != EXPECTED_FORMATS[mime_type]:
                    raise ImagePreflightError("decoded image format disagrees with detected signature")
                raw_width, raw_height = probe.size
                if raw_width <= 0 or raw_height <= 0:
                    raise ImagePreflightError("image dimensions are invalid")
                if raw_width * raw_height > max_pixels:
                    raise ImagePreflightError(f"pixel count exceeds limit ({raw_width * raw_height} > {max_pixels})")
                if min(raw_width, raw_height) < min_dimension:
                    raise ImagePreflightError(f"image dimensions below minimum {min_dimension}px")
                probe.verify()

            with Image.open(path) as decoded:
                decoded.load()
                oriented = ImageOps.exif_transpose(decoded)
                width, height = oriented.size
                has_alpha = "A" in decoded.getbands() or "transparency" in decoded.info
                exif_orientation = decoded.getexif().get(274, 1)
    except ImagePreflightError:
        raise
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImagePreflightError(f"image decode/validation failed: {exc}") from exc

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    return {
        "asset_name": path.name,
        "mime_type": mime_type,
        "format": image_format,
        "byte_size": metadata.st_size,
        "sha256": digest.hexdigest(),
        "width": width,
        "height": height,
        "raw_width": raw_width,
        "raw_height": raw_height,
        "exif_orientation": exif_orientation,
        "has_alpha": bool(has_alpha),
        "original_modified": False,
        "validation": "PASS",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--max-bytes", type=int, default=20 * 1024 * 1024)
    parser.add_argument("--max-pixels", type=int, default=40_000_000)
    parser.add_argument("--min-dimension", type=int, default=256)
    args = parser.parse_args()
    try:
        result = inspect_image(
            args.image,
            max_bytes=args.max_bytes,
            max_pixels=args.max_pixels,
            min_dimension=args.min_dimension,
        )
    except (ImagePreflightError, OSError) as exc:
        print(json.dumps({"validation": "REJECTED", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
