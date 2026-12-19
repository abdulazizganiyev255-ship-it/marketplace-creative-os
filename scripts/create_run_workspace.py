#!/usr/bin/env python3
"""Create an isolated order workspace without writing into the repository."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RUN_ID_RE = re.compile(r"^run-[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
REVISION_RE = re.compile(r"^(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})$")
RUN_DIRECTORIES = (
    "01-intake",
    "02-research",
    "03-product-truth",
    "04-marketing",
    "05-creative-plan",
    "06-approvals",
    "07-source-assets",
    "08-generated-candidates",
    "09-composites",
    "10-quality-audit",
    "11-exports",
    "12-logs",
)


class WorkspaceError(ValueError):
    """Raised when a run workspace cannot be safely initialized."""


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def create_run_workspace(
    repository_root: Path,
    workspace_root: Path,
    run_id: str,
    repository_revision: str,
) -> Path:
    if not RUN_ID_RE.fullmatch(run_id):
        raise WorkspaceError("run_id must match run- followed by 1-80 safe characters")
    if not REVISION_RE.fullmatch(repository_revision):
        raise WorkspaceError("repository_revision must be a 40- or 64-character Git commit SHA")

    repo = repository_root.resolve(strict=True)
    try:
        revision_check = subprocess.run(
            ["git", "-C", str(repo), "cat-file", "-t", repository_revision],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:
        raise WorkspaceError(f"cannot verify repository revision with Git: {exc}") from exc
    if revision_check.returncode != 0 or revision_check.stdout.strip() != "commit":
        detail = revision_check.stderr.strip()
        raise WorkspaceError(
            "repository_revision is not an available commit object in this repository; "
            f"fetch the commit before starting the order. Git detail: {detail}"
        )
    prospective_workspace = workspace_root.expanduser().resolve(strict=False)
    if _is_relative_to(prospective_workspace, repo):
        raise WorkspaceError("run workspace must be outside the Git repository; repository is read-only during orders")
    prospective_workspace.mkdir(parents=True, exist_ok=True)
    workspace = prospective_workspace.resolve(strict=True)
    if _is_relative_to(workspace, repo):
        raise WorkspaceError("run workspace must be outside the Git repository; repository is read-only during orders")

    target = workspace / run_id
    if target.exists() or target.is_symlink():
        raise WorkspaceError(f"run workspace already exists: {target}")

    target.mkdir(mode=0o700)
    try:
        for relative in RUN_DIRECTORIES:
            (target / relative).mkdir(mode=0o700)
        metadata: dict[str, Any] = {
            "workspace_schema_version": "1.0",
            "run_id": run_id,
            "repository_revision": repository_revision.lower(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "INTAKE",
            "repository_mutation_allowed": False,
            "directories": list(RUN_DIRECTORIES),
        }
        temporary = target / ".run-context.json.tmp"
        final = target / "run-context.json"
        temporary.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(final)
    except Exception:
        for child in sorted(target.rglob("*"), reverse=True):
            if child.is_file() or child.is_symlink():
                child.unlink()
            elif child.is_dir():
                child.rmdir()
        target.rmdir()
        raise
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--workspace-root", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--repository-revision", required=True)
    args = parser.parse_args()
    try:
        result = create_run_workspace(
            args.repository_root, args.workspace_root, args.run_id, args.repository_revision
        )
    except (OSError, WorkspaceError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 2
    print(f"CREATED: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
