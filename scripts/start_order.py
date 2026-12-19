#!/usr/bin/env python3
"""Initialize an isolated order run and copy its submitted inputs without altering originals."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from create_run_workspace import create_run_workspace, WorkspaceError
from preflight_image_asset import ImagePreflightError, inspect_image

ROOT = Path(__file__).resolve().parents[1]
INTAKE_SCHEMA = ROOT / "schemas" / "order-intake.schema.json"
TRUTH_SCHEMA = ROOT / "schemas" / "product-truth.schema.json"


class OrderStartError(ValueError):
    """Raised when submitted order inputs cannot be safely staged."""


def _read_regular_file(path: Path, label: str) -> bytes:
    try:
        info = path.lstat()
    except OSError as exc:
        raise OrderStartError(f"cannot access {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise OrderStartError(f"{label} must be a regular non-symlink file")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise OrderStartError(f"cannot read {label}: {exc}") from exc


def _validate(data: Any, schema_path: Path, label: str) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda item: list(item.absolute_path))
    if errors:
        details = "; ".join(f"{list(error.absolute_path)}: {error.message}" for error in errors)
        raise OrderStartError(f"invalid {label}: {details}")


def _check_identity(order_product: dict[str, Any], truth_identity: dict[str, Any]) -> None:
    for order_key, truth_key in (("brand", "brand"), ("name", "product"), ("variant", "variant"), ("sku", "sku")):
        expected = order_product.get(order_key)
        actual = truth_identity.get(truth_key)
        if expected is not None and actual is None:
            raise OrderStartError(f"Product Truth is missing intake identity field {order_key}")
        if expected is not None and actual is not None and str(expected).strip().casefold() != str(actual).strip().casefold():
            raise OrderStartError(f"product identity mismatch for {order_key}: intake={expected!r}, Product Truth={actual!r}")


def start_order(
    request_file: Path,
    workspace_root: Path,
    run_id: str,
    repository_revision: str,
    product_truth_file: Path | None = None,
    source_assets: list[Path] | None = None,
) -> Path:
    request_bytes = _read_regular_file(request_file, "order request")
    try:
        request = json.loads(request_bytes)
    except json.JSONDecodeError as exc:
        raise OrderStartError(f"order request is not valid JSON: {exc}") from exc
    if not isinstance(request, dict):
        raise OrderStartError("order request root must be a JSON object")
    if request.get("run_id") != run_id:
        raise OrderStartError("request run_id does not match --run-id")
    if request.get("source_asset_files"):
        raise OrderStartError("do not prefill source_asset_files; pass original images with repeated --source-asset")
    request["source_asset_files"] = []
    _validate(request, INTAKE_SCHEMA, "order request")

    truth_bytes = None
    if product_truth_file is not None:
        truth_bytes = _read_regular_file(product_truth_file, "Product Truth")
        try:
            truth = json.loads(truth_bytes)
        except json.JSONDecodeError as exc:
            raise OrderStartError(f"Product Truth is not valid JSON: {exc}") from exc
        _validate(truth, TRUTH_SCHEMA, "Product Truth")
        _check_identity(request["product"], truth["identity"])

    staged_assets = []
    seen_names: set[str] = set()
    for source in source_assets or []:
        source = source.expanduser()
        try:
            preflight = inspect_image(source)
        except (ImagePreflightError, OSError) as exc:
            raise OrderStartError(f"source image rejected ({source}): {exc}") from exc
        normalized_name = source.name.casefold()
        if normalized_name in seen_names:
            raise OrderStartError(f"duplicate source image filename (case-insensitive): {source.name}; rename files before intake")
        seen_names.add(normalized_name)
        relative = f"07-source-assets/{source.name}"
        request["source_asset_files"].append(relative)
        staged_assets.append((source, relative, preflight["sha256"]))

    target = create_run_workspace(ROOT, workspace_root, run_id, repository_revision)
    try:
        intake_dir = target / "01-intake"
        (intake_dir / "order-request.submitted.json").write_bytes(request_bytes)
        (intake_dir / "order-request.json").write_text(
            json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if truth_bytes is not None:
            (target / "03-product-truth" / "product-truth.json").write_bytes(truth_bytes)
        for source, relative, expected_sha in staged_assets:
            destination = target / relative
            shutil.copyfile(source, destination)
            copied = inspect_image(destination)
            if copied["sha256"] != expected_sha:
                raise OrderStartError(f"source changed during staging; copied asset hash mismatch: {source.name}")
        return target
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--product-truth", type=Path)
    parser.add_argument("--source-asset", action="append", default=[], type=Path)
    parser.add_argument("--workspace-root", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--repository-revision", required=True)
    args = parser.parse_args()
    try:
        run_root = start_order(
            args.request, args.workspace_root, args.run_id, args.repository_revision,
            args.product_truth, args.source_asset,
        )
    except (OSError, OrderStartError, WorkspaceError) as exc:
        print(f"ORDER NOT STARTED: {exc}", file=sys.stderr)
        return 2
    print(f"ORDER WORKSPACE: {run_root}")
    print(f"RUN ID: {args.run_id}")
    print(f"ORIGINAL IMAGES STAGED: {len(args.source_asset)}")
    print("REPOSITORY MUTATION: FORBIDDEN")
    print("NEXT: python scripts/build_decision_packet.py --run-root <workspace>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
