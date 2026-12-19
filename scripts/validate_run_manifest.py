#!/usr/bin/env python3
"""Validate a Marketplace Creative OS run manifest and optional file provenance."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from preflight_image_asset import ImagePreflightError, inspect_image

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "schemas" / "run-manifest.schema.json"


def _safe_path(root: Path, relative_path: str) -> tuple[Path | None, str | None]:
    root_resolved = root.resolve()
    unresolved = root / relative_path
    current = root_resolved
    for part in Path(relative_path).parts:
        if part in {"", "."}:
            continue
        if part == "..":
            current = current.parent
        else:
            current = current / part
        if current.is_symlink():
            return None, f"symbolic-link path component is not accepted: {relative_path}"
    candidate = unresolved.resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError:
        return None, f"path escapes run root: {relative_path}"
    return candidate, None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_manifest(
    manifest: dict[str, Any],
    schema_path: Path | None = None,
    root: Path | None = None,
    verify_files: bool = False,
) -> list[str]:
    schema_file = schema_path or DEFAULT_SCHEMA
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"schema at {list(error.absolute_path) or ['<root>']}: {error.message}"
        for error in validator.iter_errors(manifest)
    ]
    if errors:
        return errors

    asset_ids = [asset["asset_id"] for asset in manifest["assets"]]
    known_assets = set(asset_ids)
    if len(asset_ids) != len(known_assets):
        errors.append("duplicate asset_id in assets")

    generation_ids = [run["generation_id"] for run in manifest["generation_runs"]]
    if len(generation_ids) != len(set(generation_ids)):
        errors.append("duplicate generation_id in generation_runs")

    approval_ids = [approval["approval_id"] for approval in manifest["approvals"]]
    if len(approval_ids) != len(set(approval_ids)):
        errors.append("duplicate approval_id in approvals")

    frozen_plan_hash = manifest["artifacts"]["gallery_plan"]["sha256"].lower()
    for approval in manifest["approvals"]:
        if approval["scope"] in {"plan", "paid_generation"}:
            if approval.get("plan_sha256", "").lower() != frozen_plan_hash:
                errors.append(
                    f"approval {approval['approval_id']} plan_sha256 mismatch with gallery_plan artifact"
                )

    for asset in manifest["assets"]:
        preflight = asset.get("preflight")
        if preflight is not None:
            expected = {
                "sha256": asset["sha256"].lower(),
                "byte_size": asset["bytes"],
                "mime_type": asset["media_type"],
                "width": asset.get("width"),
                "height": asset.get("height"),
            }
            for field, expected_value in expected.items():
                if expected_value is not None and preflight[field] != expected_value:
                    errors.append(
                        f"asset {asset['asset_id']} preflight {field} mismatch with manifest asset record"
                    )
        for parent_id in asset.get("derived_from", []):
            if parent_id not in known_assets:
                errors.append(
                    f"asset {asset['asset_id']} has unknown derived_from asset_id: {parent_id}"
                )

    for run in manifest["generation_runs"]:
        for asset_id in run.get("reference_asset_ids", []) + run["output_asset_ids"]:
            if asset_id not in known_assets:
                errors.append(
                    f"generation {run['generation_id']} references unknown asset_id: {asset_id}"
                )

    if verify_files:
        if root is None:
            errors.append("--verify-files requires an explicit run root")
            return errors
        references = [
            value for key, value in manifest["artifacts"].items()
            if key != "design_briefs"
        ]
        references.extend(manifest["artifacts"].get("design_briefs", []))
        references.extend(manifest["quality_reports"])
        for item in references:
            path, path_error = _safe_path(root, item["path"])
            if path_error:
                errors.append(path_error)
                continue
            if not path.is_file():
                errors.append(f"referenced artifact does not exist: {item['path']}")
                continue
            if _sha256(path).lower() != item["sha256"].lower():
                errors.append(f"SHA-256 mismatch for artifact: {item['path']}")

        for asset in manifest["assets"]:
            path, path_error = _safe_path(root, asset["path"])
            if path_error:
                errors.append(path_error)
                continue
            try:
                if path.is_symlink():
                    errors.append(f"symbolic-link asset path is not accepted: {asset['path']}")
                    continue
                if not path.is_file():
                    errors.append(f"asset file does not exist: {asset['path']}")
                    continue
                if asset.get("preflight") is not None:
                    try:
                        actual = inspect_image(path)
                    except (ImagePreflightError, OSError) as exc:
                        errors.append(f"image preflight failed for asset {asset['path']}: {exc}")
                        continue
                    comparisons = {
                        "sha256": asset["sha256"].lower(),
                        "byte_size": asset["bytes"],
                        "mime_type": asset["media_type"],
                        "width": asset.get("width"),
                        "height": asset.get("height"),
                    }
                    for field, expected_value in comparisons.items():
                        actual_value = actual["byte_size" if field == "byte_size" else field]
                        if expected_value is not None and actual_value != expected_value:
                            errors.append(f"{field} mismatch for preflight asset: {asset['path']}")
                    for field in ("width", "height", "format", "raw_width", "raw_height", "exif_orientation", "has_alpha"):
                        if actual[field] != asset["preflight"][field]:
                            errors.append(f"preflight metadata mismatch ({field}) for asset: {asset['path']}")
                else:
                    if path.stat().st_size != asset["bytes"]:
                        errors.append(f"byte-size mismatch for asset: {asset['path']}")
                    if _sha256(path).lower() != asset["sha256"].lower():
                        errors.append(f"SHA-256 mismatch for asset: {asset['path']}")
            except OSError as exc:
                errors.append(f"cannot verify asset {asset['path']}: {exc}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Path to run-manifest.json")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--root", type=Path, help="Run root for --verify-files")
    parser.add_argument("--verify-files", action="store_true", help="Verify referenced files, byte sizes and SHA-256")
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        errors = validate_manifest(
            manifest,
            schema_path=args.schema,
            root=args.root or args.manifest.parent,
            verify_files=args.verify_files,
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"INVALID: {exc}")
        return 2

    if errors:
        print("INVALID RUN MANIFEST")
        for error in errors:
            print(f"- {error}")
        return 1

    print("VALID RUN MANIFEST")
    if args.verify_files:
        print("Referenced files, byte sizes, and SHA-256 digests verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
