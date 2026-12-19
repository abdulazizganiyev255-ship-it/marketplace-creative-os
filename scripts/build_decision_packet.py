#!/usr/bin/env python3
"""Build a deterministic, evidence-bounded decision packet for one isolated order run."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from preflight_image_asset import ImagePreflightError, inspect_image

ROOT = Path(__file__).resolve().parents[1]
INTAKE_SCHEMA = ROOT / "schemas" / "order-intake.schema.json"
TRUTH_SCHEMA = ROOT / "schemas" / "product-truth.schema.json"


class DecisionPacketError(ValueError):
    """Raised when order inputs are unsafe, inconsistent, or invalid."""


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DecisionPacketError(f"cannot read valid JSON from {path}: {exc}") from exc


def _schema_errors(data: Any, schema_path: Path) -> list[str]:
    schema = _load_json(schema_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [
        f"{list(error.absolute_path) or ['<root>']}: {error.message}"
        for error in sorted(validator.iter_errors(data), key=lambda item: list(item.absolute_path))
    ]


def _assert_run_root(run_root: Path) -> tuple[Path, dict[str, Any]]:
    root = run_root.expanduser().resolve(strict=True)
    repository = ROOT.resolve(strict=True)
    try:
        root.relative_to(repository)
    except ValueError:
        pass
    else:
        raise DecisionPacketError("run root must be outside the Git repository")
    context_path = _safe_run_file(root, "run-context.json")
    context = _load_json(context_path)
    if context.get("repository_mutation_allowed") is not False:
        raise DecisionPacketError("run context does not explicitly prohibit repository mutation")
    if not re.fullmatch(r"run-[A-Za-z0-9][A-Za-z0-9._-]{0,79}", str(context.get("run_id", ""))):
        raise DecisionPacketError("run context has an invalid run_id")
    revision = str(context.get("repository_revision", ""))
    if not re.fullmatch(r"(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})", revision):
        raise DecisionPacketError("run context is missing a valid pinned repository revision")
    try:
        checked = subprocess.run(
            ["git", "-C", str(repository), "cat-file", "-t", revision],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:
        raise DecisionPacketError(f"cannot verify pinned repository revision: {exc}") from exc
    if checked.returncode != 0 or checked.stdout.strip() != "commit":
        raise DecisionPacketError("pinned repository revision is not an available commit in this repository")
    return root, context


def _safe_run_file(root: Path, relative: str) -> Path:
    unresolved = root / relative
    current = root
    for part in Path(relative).parts:
        if part in {"", "."}:
            continue
        if part == "..":
            current = current.parent
        else:
            current = current / part
        if current.is_symlink():
            raise DecisionPacketError(f"symbolic-link input path is not accepted: {relative}")
    try:
        candidate = unresolved.resolve(strict=True)
    except OSError as exc:
        raise DecisionPacketError(f"input file is missing or unreadable: {relative}") from exc
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise DecisionPacketError(f"input path escapes run workspace: {relative}") from exc
    if not candidate.is_file():
        raise DecisionPacketError(f"input must be a regular file: {relative}")
    return candidate


def _match_identity(order_product: dict[str, Any], truth_identity: dict[str, Any]) -> list[str]:
    errors = []
    pairs = (("brand", "brand"), ("name", "product"), ("variant", "variant"), ("sku", "sku"))
    for order_key, truth_key in pairs:
        expected = order_product.get(order_key)
        actual = truth_identity.get(truth_key)
        if expected is not None and actual is None:
            errors.append(f"Product Truth is missing intake identity field {order_key} ({truth_key})")
        elif expected is not None and actual is not None and str(expected).strip().casefold() != str(actual).strip().casefold():
            errors.append(f"product identity mismatch: intake {order_key}={expected!r}, Product Truth {truth_key}={actual!r}")
    return errors


def _slide_plan(
    truth: dict[str, Any] | None,
    slot_count: int,
    source_asset_preflight: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    facts = (truth or {}).get("facts", [])
    claims = (truth or {}).get("claims", [])
    verified_facts = [item for item in facts if item["status"] == "verified"]
    reported_facts = [item for item in facts if item["status"] == "source_reported"]
    allowed_claims = [item for item in claims if item["status"] == "allowed" and item.get("evidence")]
    unsupported_allowed_claims = [item for item in claims if item["status"] == "allowed" and not item.get("evidence")]
    conditional_claims = [item for item in claims if item["status"] == "conditional"]
    slots = [
        ("hero", "Identify the exact product and variant", "Bu aynan qaysi mahsulot va qaysi variant?", "Use the original product asset; protect packaging and typography.", "identity"),
        ("verified-facts", "Separate independently verified facts from label/source-reported facts", "Qaysi faktlar mustaqil tekshirilgan, qaysilari faqat yorliqda ko‘rsatilgan?", "Keep verified and source-reported facts visibly distinct; never present label text as independent verification.", "facts"),
        ("claim-review", "Translate allowed claims into clear buyer value; review conditional claims before use", "Qaysi foyda haqidagi da’volar dalil bilan asoslangan?", "Do not publish conditional or blocked claims without required evidence.", "claims"),
        ("usage-and-safety", "Answer usage, ingredient, warning, and suitability questions only where documented", "Qanday foydalaniladi va qanday ogohlantirishlar bor?", "Hold this slot if the label or authoritative evidence is missing.", "usage"),
        ("objection-resolution", "Resolve the most material buyer uncertainty with evidence", "Xaridorning eng muhim shubhasi nimada va uni nima isbotlaydi?", "Use research and evidence; never invent comparisons or guarantees.", "objections"),
        ("packaging-and-proof", "Show package details, quantity, variant, or authenticity evidence that can actually be inspected", "Qadoq, miqdor va variant bo‘yicha nimani tekshirish mumkin?", "Use real source photography; do not fabricate seals or certifications.", "proof"),
        ("comparison", "Compare only against sourced, like-for-like specifications", "Muqobil mahsulotlardan farqi dalil bilan nimada?", "Omit if no comparable source data exists.", "comparison"),
    ]
    result = []
    for index in range(slot_count):
        if index < len(slots):
            slug, objective, question, route, kind = slots[index]
        else:
            slug = f"buyer-question-{index + 1}"
            objective = "Add only a distinct, evidence-backed buyer answer; otherwise omit this slot."
            question = "Bu qo‘shimcha slayd xaridorning qaysi yangi savoliga javob beradi?"
            route = "Do not create filler; require a distinct evidence-backed purpose."
            kind = "additional"
        evidence = []
        state = "DRAFT_REQUIRES_HUMAN_REVIEW"
        if kind == "identity":
            evidence = {"product_identity": (truth or {}).get("identity"), "preflighted_source_images": source_asset_preflight}
            if not source_asset_preflight:
                state = "BLOCKED_MISSING_SOURCE_IMAGES"
        elif kind == "facts":
            evidence = {
                "verified_facts": [{"field": x["field"], "value": x["value"], "source": x["source"]} for x in verified_facts],
                "source_reported_facts": [{"field": x["field"], "value": x["value"], "source": x["source"]} for x in reported_facts],
            }
            if not verified_facts and not reported_facts:
                state = "BLOCKED_MISSING_FACTS"
            elif not verified_facts:
                state = "SOURCE_REPORTED_ONLY_REQUIRES_REVIEW"
        elif kind == "claims":
            evidence = {
                "evidence_backed_allowed_claims": [{"claim": x["claim"], "evidence": x["evidence"]} for x in allowed_claims],
                "conditional_claims": [{"claim": x["claim"], "evidence": x["evidence"], "qualification": x.get("qualification")} for x in conditional_claims],
                "allowed_claims_missing_evidence": [{"claim": x["claim"]} for x in unsupported_allowed_claims],
            }
            if not allowed_claims:
                state = "BLOCKED_NO_EVIDENCE_BACKED_ALLOWED_CLAIMS"
        elif kind == "usage":
            evidence = [x for x in facts if any(term in x["field"].casefold() for term in ("usage", "direction", "ingredient", "warning", "allergen", "serving")) and x["status"] in {"verified", "source_reported"}]
            if not evidence:
                state = "BLOCKED_MISSING_USAGE_EVIDENCE"
        elif kind == "objections":
            evidence = {"unknowns": (truth or {}).get("unknowns", []), "conflicts": (truth or {}).get("conflicts", [])}
            state = "RESEARCH_REQUIRED"
        elif kind == "proof":
            evidence = {
                "preflighted_source_images": source_asset_preflight,
                "available_assets_reported_in_truth": (truth or {}).get("asset_assessment", {}).get("available", []),
                "missing_assets_reported_in_truth": (truth or {}).get("asset_assessment", {}).get("missing", []),
            }
            if not source_asset_preflight:
                state = "BLOCKED_MISSING_SOURCE_ASSETS"
        elif kind in {"comparison", "additional"}:
            state = "OPTIONAL_REQUIRES_DISTINCT_EVIDENCE"
        result.append({
            "slide_number": index + 1,
            "slot_id": slug,
            "objective": objective,
            "buyer_question": question,
            "production_constraint": route,
            "status": state,
            "evidence": evidence,
            "copy_approved": False,
        })
    return result


def build_decision_packet(run_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    root, context = _assert_run_root(run_root)
    intake_path = _safe_run_file(root, "01-intake/order-request.json")
    intake = _load_json(intake_path)
    intake_errors = _schema_errors(intake, INTAKE_SCHEMA)
    if intake_errors:
        raise DecisionPacketError("invalid order intake: " + " | ".join(intake_errors))
    if intake["run_id"] != context.get("run_id"):
        raise DecisionPacketError("order intake run_id does not match run-context.json")

    truth_path = root / "03-product-truth" / "product-truth.json"
    truth = None
    truth_errors: list[str] = []
    if truth_path.exists() or truth_path.is_symlink():
        truth_path = _safe_run_file(root, "03-product-truth/product-truth.json")
        truth = _load_json(truth_path)
        truth_errors = _schema_errors(truth, TRUTH_SCHEMA)
        if truth_errors:
            raise DecisionPacketError("invalid Product Truth: " + " | ".join(truth_errors))
        identity_errors = _match_identity(intake["product"], truth["identity"])
        if identity_errors:
            raise DecisionPacketError(" | ".join(identity_errors))

    source_asset_preflight: list[dict[str, Any]] = []
    for relative_path in intake.get("source_asset_files", []):
        asset_path = _safe_run_file(root, relative_path)
        try:
            preflight = inspect_image(asset_path)
        except (ImagePreflightError, OSError) as exc:
            raise DecisionPacketError(f"source asset failed image preflight ({relative_path}): {exc}") from exc
        source_asset_preflight.append({
            "path": relative_path,
            "mime_type": preflight["mime_type"],
            "format": preflight["format"],
            "byte_size": preflight["byte_size"],
            "sha256": preflight["sha256"],
            "width": preflight["width"],
            "height": preflight["height"],
            "raw_width": preflight["raw_width"],
            "raw_height": preflight["raw_height"],
            "exif_orientation": preflight["exif_orientation"],
            "has_alpha": preflight["has_alpha"],
            "validation": preflight["validation"],
        })

    requested_slots = intake["deliverables"].get("gallery_slots", 5)
    slides = _slide_plan(truth, requested_slots, source_asset_preflight)
    truth_digest = hashlib.sha256(truth_path.read_bytes()).hexdigest() if truth is not None else None
    plan = {
        "plan_schema_version": "1.0",
        "run_id": intake["run_id"],
        "marketplace": intake["marketplace"],
        "locale": intake["locale"],
        "product": intake["product"],
        "gallery_strategy": "one primary buyer question per slide; no filler slides",
        "slot_count": requested_slots,
        "slot_count_source": "customer_request" if "gallery_slots" in intake["deliverables"] else "system_default_5",
        "slides": slides,
        "source_digests": {
            "order_intake_sha256": hashlib.sha256(intake_path.read_bytes()).hexdigest(),
            "product_truth_sha256": truth_digest,
            "source_asset_sha256": [item["sha256"] for item in source_asset_preflight],
        },
        "generation_authorized": False,
    }
    plan_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    plan_digest = hashlib.sha256(plan_bytes).hexdigest()
    conflicts = (truth or {}).get("conflicts", [])
    unknowns = (truth or {}).get("unknowns", [])
    asset_assessment = (truth or {}).get("asset_assessment", {"available": [], "missing": ["Product Truth and source assets not supplied"], "fidelity_risks": []})
    packet = {
        "packet_schema_version": "1.0",
        "run_id": intake["run_id"],
        "decision_status": "READY_FOR_HUMAN_REVIEW" if truth is not None else "BLOCKED_MISSING_PRODUCT_TRUTH",
        "order_summary": {
            "customer_brief": intake["customer_brief"],
            "product": intake["product"],
            "marketplace": intake["marketplace"],
            "locale": intake["locale"],
            "deliverables": intake["deliverables"],
            "budget": intake["budget"],
            "constraints": intake.get("constraints", []),
            "source_asset_files": intake.get("source_asset_files", []),
        },
        "evidence_status": {
            "product_truth_present": truth is not None,
            "product_truth_sha256": truth_digest,
            "verified_facts": [x for x in (truth or {}).get("facts", []) if x["status"] == "verified"],
            "source_reported_facts": [x for x in (truth or {}).get("facts", []) if x["status"] == "source_reported"],
            "allowed_claims_with_evidence": [x for x in (truth or {}).get("claims", []) if x["status"] == "allowed" and x.get("evidence")],
            "allowed_claims_missing_evidence": [x for x in (truth or {}).get("claims", []) if x["status"] == "allowed" and not x.get("evidence")],
            "conditional_claims": [x for x in (truth or {}).get("claims", []) if x["status"] == "conditional"],
            "blocked_claims": [x for x in (truth or {}).get("claims", []) if x["status"] == "blocked"],
            "conflicts": conflicts,
            "unknowns": unknowns,
            "asset_assessment": asset_assessment,
            "source_asset_preflight": source_asset_preflight,
        },
        "production_blockers": (
            (["Product Truth is missing"] if truth is None else [])
            + (["No original product image passed preflight"] if not source_asset_preflight else [])
            + (["Product Truth contains unresolved conflicts"] if conflicts else [])
        ),
        "recommended_decisions": [
            {"decision": "gallery_size", "value": requested_slots, "rationale": "Use the requested count; default is five purposeful slots, not a forced seven-image template."},
            {"decision": "claim_policy", "value": "verified_and_source_reported_facts_only; conditional_claims_require_review", "rationale": "Do not convert unknown or conditional facts into definitive marketing copy."},
            {"decision": "product_identity", "value": "preserve_original_packaging", "rationale": "Never regenerate, distort, or rewrite product-defining packaging details."},
            {"decision": "production_spend", "value": "zero_before_explicit_approval", "rationale": "This packet is planning-only; no provider calls are made."},
        ],
        "draft_gallery_plan": plan,
        "draft_gallery_plan_sha256": plan_digest,
        "approval_gate": {
            "plan_approved": False,
            "paid_generation_approved": False,
            "authorized_call_limit": 0,
            "authorized_spend": 0,
            "generation_allowed": False,
            "required_user_action": "Review the evidence, resolve material unknowns, and explicitly approve this exact plan digest before any paid generation.",
        },
        "limitations": [
            "This packet is deterministic and does not perform external product research.",
            "Source-reported facts are not independently verified.",
            "Uzum-specific image/export compliance remains NOT_ASSESSED until current official requirements are sourced.",
            "No AI provider was called and no image was generated.",
        ],
    }
    return packet, plan



def write_decision_packet(run_root: Path, packet: dict[str, Any], plan: dict[str, Any]) -> tuple[Path, Path]:
    root, _ = _assert_run_root(run_root)
    output_dir = root / "05-creative-plan"
    if output_dir.is_symlink():
        raise DecisionPacketError("decision output directory must not be a symbolic link")
    output_dir.mkdir(mode=0o700, exist_ok=True)
    resolved_output = output_dir.resolve(strict=True)
    try:
        resolved_output.relative_to(root)
    except ValueError as exc:
        raise DecisionPacketError("decision output directory escapes the run workspace") from exc
    packet_path = resolved_output / "decision-packet.json"
    plan_path = resolved_output / "draft-gallery-plan.json"
    created: list[Path] = []
    try:
        for path, value in ((packet_path, packet), (plan_path, plan)):
            with path.open("x", encoding="utf-8") as stream:
                created.append(path)
                stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
    except Exception:
        for path in created:
            try:
                path.unlink()
            except OSError:
                pass
        raise
    return packet_path, plan_path

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        packet, plan = build_decision_packet(args.run_root)
        packet_path, plan_path = write_decision_packet(args.run_root, packet, plan)
    except (OSError, DecisionPacketError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(f"DECISION PACKET: {packet_path}")
    print(f"DRAFT PLAN SHA-256: {packet['draft_gallery_plan_sha256']}")
    print(f"STATUS: {packet['decision_status']}")
    print("PAID GENERATION: DISABLED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
