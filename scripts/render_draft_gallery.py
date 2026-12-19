#!/usr/bin/env python3
"""Render a safe, deterministic draft gallery from an approved order workspace.

This local compositor does not call an AI provider and never edits source assets.
It produces review previews only; it is not a marketplace-compliance validator.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

from build_decision_packet import (
    DecisionPacketError,
    _assert_run_root,
    _safe_run_file,
)
from preflight_image_asset import ImagePreflightError, inspect_image


ROOT = Path(__file__).resolve().parents[1]
CANVAS = (1200, 1500)
BG_TOP = (12, 17, 24)
BG_BOTTOM = (24, 31, 40)
PAPER = (245, 243, 236)
MUTED = (177, 185, 190)
ACCENT = (226, 161, 73)
PANEL = (34, 42, 51)


class GalleryRenderError(ValueError):
    """Raised when a draft gallery cannot be rendered safely."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["DejaVuSans-Bold.ttf", "arialbd.ttf"] if bold
        else ["DejaVuSans.ttf", "arial.ttf"]
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: Any, max_width: int) -> list[str]:
    words = str(text).split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), trial, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines or [""]


def _draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    font: Any,
    fill: tuple[int, int, int],
    max_width: int,
    line_gap: int = 16,
    max_lines: int = 5,
) -> int:
    x, y = xy
    lines = _wrap(draw, text, font, max_width)[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += draw.textbbox((0, 0), line, font=font)[3] + line_gap
    return y


def _background() -> Image.Image:
    image = Image.new("RGB", CANVAS)
    draw = ImageDraw.Draw(image)
    for y in range(CANVAS[1]):
        ratio = y / max(1, CANVAS[1] - 1)
        color = tuple(round(BG_TOP[i] * (1 - ratio) + BG_BOTTOM[i] * ratio) for i in range(3))
        draw.line((0, y, CANVAS[0], y), fill=color)
    draw.ellipse((760, -250, 1420, 410), fill=(29, 39, 49))
    draw.ellipse((-420, 1040, 360, 1820), fill=(18, 25, 33))
    return image


def _load_source(root: Path, packet: dict[str, Any], plan: dict[str, Any]) -> tuple[Image.Image, dict[str, Any]]:
    records = packet.get("evidence_status", {}).get("source_asset_preflight", [])
    if not records:
        raise GalleryRenderError("no original product image passed preflight; add a clean source image and rebuild the decision packet")
    source = records[0]
    relative = source.get("path")
    if not isinstance(relative, str) or not relative:
        raise GalleryRenderError("first source image has no safe run-relative path")
    path = _safe_run_file(root, relative)
    actual = inspect_image(path)
    if actual["sha256"] != source.get("sha256"):
        raise GalleryRenderError("source image SHA-256 changed after decision packet creation")
    expected_hashes = plan.get("source_digests", {}).get("source_asset_sha256", [])
    if actual["sha256"] not in expected_hashes:
        raise GalleryRenderError("source image is not bound to the frozen Gallery Plan")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
        try:
            opened_stat = os.fstat(fd)
            if not os.path.isfile(path) or (opened_stat.st_dev, opened_stat.st_ino) != (path.stat().st_dev, path.stat().st_ino):
                raise GalleryRenderError("source image changed during secure open")
            chunks = []
            while True:
                chunk = os.read(fd, 1024 * 1024)
                if not chunk:
                    break
                chunks.append(chunk)
            final_stat = os.fstat(fd)
        finally:
            os.close(fd)
        source_bytes = b"".join(chunks)
        if (opened_stat.st_size, opened_stat.st_mtime_ns, opened_stat.st_ctime_ns) != (final_stat.st_size, final_stat.st_mtime_ns, final_stat.st_ctime_ns):
            raise GalleryRenderError("source image changed while being read")
        if _sha256(source_bytes) != actual["sha256"]:
            raise GalleryRenderError("source image changed between preflight and render")
        with Image.open(io.BytesIO(source_bytes)) as opened:
            opened.load()
            source_image = ImageOps.exif_transpose(opened).convert("RGBA")
    except GalleryRenderError:
        raise
    except OSError as exc:
        raise GalleryRenderError(f"cannot securely read source product image: {exc}") from exc
    return source_image, {
        "path": relative,
        "sha256": actual["sha256"],
        "width": actual["width"],
        "height": actual["height"],
        "mime_type": actual["mime_type"],
    }


def _paste_contained(
    canvas: Image.Image,
    source: Image.Image,
    bounds: tuple[int, int, int, int],
    background: tuple[int, int, int] = (250, 249, 245),
) -> None:
    x1, y1, x2, y2 = bounds
    width, height = x2 - x1, y2 - y1
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(bounds, radius=28, fill=background)
    contained = source.copy()
    contained.thumbnail((width - 52, height - 52), Image.Resampling.LANCZOS)
    x = x1 + (width - contained.width) // 2
    y = y1 + (height - contained.height) // 2
    canvas.paste(contained, (x, y), contained)


def _watermark(canvas: Image.Image) -> None:
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((38, 38, 274, 92), radius=22, fill=(42, 51, 59))
    draw.text((60, 52), "DRAFT PREVIEW", font=_font(23, True), fill=ACCENT)


def _render_hero(product: dict[str, Any], source: Image.Image) -> Image.Image:
    canvas = _background()
    draw = ImageDraw.Draw(canvas)
    draw.text((76, 150), str(product.get("brand", "")).upper(), font=_font(30, True), fill=ACCENT)
    draw.line((76, 205, 250, 205), fill=ACCENT, width=4)
    y = _draw_wrapped(draw, str(product.get("name", "PRODUCT")), (76, 250), _font(66, True), PAPER, 1020, 18, 3)
    variant = product.get("variant")
    if variant:
        _draw_wrapped(draw, str(variant), (78, y + 8), _font(28), MUTED, 1000, 12, 2)
    _paste_contained(canvas, source, (130, 650, 1070, 1370))
    _watermark(canvas)
    return canvas


def _render_facts(product: dict[str, Any], facts: list[dict[str, Any]], source: Image.Image) -> Image.Image:
    canvas = _background()
    draw = ImageDraw.Draw(canvas)
    draw.text((76, 150), "MAHSULOT MA’LUMOTI", font=_font(28, True), fill=ACCENT)
    _draw_wrapped(draw, str(product.get("name", "Product")), (76, 215), _font(46, True), PAPER, 1030, 12, 2)
    y = 390
    if not facts:
        _draw_wrapped(
            draw,
            "Hozircha yorliqdan olingan yoki mustaqil tasdiqlangan faktlar kiritilmagan.",
            (78, y),
            _font(28),
            MUTED,
            650,
            18,
            5,
        )
    for item in facts[:4]:
        status = item.get("status")
        label = "MUSTAQIL TASDIQLANGAN" if status == "verified" else "MANBADAN OLINGAN — MUSTAQIL TASDIQ EMAS"
        draw.rounded_rectangle((76, y, 750, y + 185), radius=24, fill=PANEL)
        draw.text((104, y + 25), label, font=_font(16, True), fill=ACCENT if status == "verified" else MUTED)
        value = f'{item.get("field", "Fact").replace("_", " ").title()}: {item.get("value", "")}'
        _draw_wrapped(draw, value, (104, y + 68), _font(25, True), PAPER, 600, 9, 3)
        y += 205
    _paste_contained(canvas, source, (790, 410, 1124, 1300))
    _watermark(canvas)
    return canvas


def _render_original(product: dict[str, Any], source: Image.Image) -> Image.Image:
    canvas = _background()
    draw = ImageDraw.Draw(canvas)
    draw.text((76, 150), "ASL MANBA RASMI", font=_font(28, True), fill=ACCENT)
    _draw_wrapped(draw, str(product.get("name", "Product")), (76, 215), _font(48, True), PAPER, 1020, 12, 2)
    _paste_contained(canvas, source, (110, 420, 1090, 1320))
    draw.text((78, 1370), "Qadoq va mahsulot identifikatsiyasi original faylga bog‘langan.", font=_font(20), fill=MUTED)
    _watermark(canvas)
    return canvas


def render_draft_gallery(run_root: Path) -> dict[str, Any]:
    root, context = _assert_run_root(run_root)
    packet_path = _safe_run_file(root, "05-creative-plan/decision-packet.json")
    plan_path = _safe_run_file(root, "05-creative-plan/draft-gallery-plan.json")
    packet = json.loads(packet_path.read_text(encoding="utf-8"))
    plan_bytes = plan_path.read_bytes()
    plan = json.loads(plan_bytes)
    digest = _sha256(plan_bytes)
    if packet.get("draft_gallery_plan_sha256") != digest:
        raise GalleryRenderError("decision packet plan digest does not match persisted Gallery Plan")
    if plan.get("run_id") != context.get("run_id") or packet.get("run_id") != context.get("run_id"):
        raise GalleryRenderError("run_id mismatch between context, packet, and Gallery Plan")
    if packet.get("decision_status") != "READY_FOR_HUMAN_REVIEW":
        raise GalleryRenderError("decision packet is not ready for human review")
    product = plan.get("product")
    if not isinstance(product, dict) or not product.get("name"):
        raise GalleryRenderError("Gallery Plan is missing product identity")
    source, source_record = _load_source(root, packet, plan)
    truth_path = root / "03-product-truth" / "product-truth.json"
    truth = {}
    if truth_path.exists() or truth_path.is_symlink():
        safe_truth_path = _safe_run_file(root, "03-product-truth/product-truth.json")
        truth_bytes = safe_truth_path.read_bytes()
        expected_truth_hash = packet.get("evidence_status", {}).get("product_truth_sha256")
        if not expected_truth_hash or _sha256(truth_bytes) != expected_truth_hash:
            raise GalleryRenderError("Product Truth changed after decision packet creation")
        truth = json.loads(truth_bytes)
    facts = [
        item for item in truth.get("facts", [])
        if item.get("status") in {"verified", "source_reported"}
    ]
    slides = [
        ("01-hero.png", _render_hero(product, source)),
        ("02-product-facts.png", _render_facts(product, facts, source)),
        ("03-original-source.png", _render_original(product, source)),
    ]
    output_dir = root / "08-previews"
    if output_dir.is_symlink():
        raise GalleryRenderError("preview output directory must not be a symbolic link")
    output_dir.mkdir(mode=0o700, exist_ok=True)
    if any((output_dir / name).exists() or (output_dir / name).is_symlink() for name, _ in slides):
        raise GalleryRenderError("draft preview files already exist; refusing to overwrite prior output")
    manifest_path = output_dir / "preview-manifest.json"
    if manifest_path.exists() or manifest_path.is_symlink():
        raise GalleryRenderError("preview manifest already exists; refusing to overwrite prior output")
    created: list[Path] = []
    outputs = []
    try:
        for name, image in slides:
            path = output_dir / name
            with path.open("xb") as stream:
                created.append(path)
                image.save(stream, format="PNG", optimize=True)
                stream.flush()
                os.fsync(stream.fileno())
            data = path.read_bytes()
            outputs.append({
                "file": name,
                "sha256": _sha256(data),
                "bytes": len(data),
                "width": image.width,
                "height": image.height,
            })
        manifest = {
            "status": "DRAFT_PREVIEW_ONLY",
            "run_id": context["run_id"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "repository_revision": context["repository_revision"],
            "gallery_plan_sha256": digest,
            "source_asset": source_record,
            "source_asset_modified": False,
            "provider_called": False,
            "marketplace_compliance": "NOT_ASSESSED",
            "outputs": outputs,
            "limitations": [
                "No AI-generated scene or background was used.",
                "Only three deterministic draft layouts are rendered.",
                "Source-reported facts are labeled and are not represented as independently verified.",
                "Human visual review and explicit release approval are still required."
            ]
        }
        with manifest_path.open("x", encoding="utf-8") as stream:
            created.append(manifest_path)
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        for path in created:
            try:
                path.unlink()
            except OSError:
                pass
        raise
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        manifest = render_draft_gallery(args.run_root)
    except (OSError, ValueError, KeyError, ImagePreflightError, DecisionPacketError, GalleryRenderError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    print("STATUS: DRAFT_PREVIEW_ONLY")
    for output in manifest["outputs"]:
        print(f'OUTPUT: {args.run_root / "08-previews" / output["file"]} ({output["width"]}x{output["height"]})')
    print("PROVIDER CALLED: NO")
    print("SOURCE ASSET MODIFIED: NO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
