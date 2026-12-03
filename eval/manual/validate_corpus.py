#!/usr/bin/env python3
"""Validate the manual benchmark inclusion contract against local snapshots."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


MIN_MANUAL_BYTES = 12 * 1024
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
README_RE = re.compile(r"(^|/)readme(?:\\.[^/]*)?$", re.IGNORECASE)
APPROVED_LICENSES = {
    "Apache-2.0",
    "Apache-2.0 OR MIT",
    "BSD-3-Clause",
    "CC-BY-3.0",
    "CC-BY-4.0",
    "MIT",
    "PostgreSQL",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_manifest(path: Path) -> dict[str, Any]:
    value = load_json(path)
    if value.get("track") != "manual":
        raise ValueError("manifest must declare track=manual")
    projects = value.get("projects")
    if not isinstance(projects, list) or len(projects) != 12:
        raise ValueError("manual round must contain exactly 12 projects")
    return value


def validate_project(project: dict[str, Any], source_root: Path) -> list[str]:
    errors: list[str] = []
    project_id = project["id"]
    prefix = f"{project_id}: "
    profile = project.get("manual_profile", {})
    sources = project.get("sources", [])
    chapters = [
        source for source in sources if source.get("role") == "manual_chapter"
    ]
    licenses = [source for source in sources if source.get("role") == "license"]

    if not COMMIT_RE.fullmatch(project.get("commit", "")):
        errors.append(prefix + "commit is not a full immutable SHA")
    if profile.get("connected_chapters") is not True:
        errors.append(prefix + "connected_chapters must be explicitly true")
    if len(chapters) < 3 or profile.get("chapter_count") != len(chapters):
        errors.append(prefix + "at least three declared manual chapters are required")
    if profile.get("procedural_count", 0) < 2:
        errors.append(prefix + "at least two procedural chapters are required")
    if not licenses or not project.get("license"):
        errors.append(
            prefix + "a pinned license source and SPDX-like label are required"
        )
    elif project["license"] not in APPROVED_LICENSES:
        errors.append(prefix + f"license is not approved: {project['license']}")

    snapshot_dir = source_root / project_id
    provenance_path = snapshot_dir / "provenance.json"
    provenance = (
        load_json(provenance_path)
        if provenance_path.is_file()
        else {"sources": []}
    )
    provenance_by_snapshot = {
        source["path"]: source for source in provenance.get("sources", [])
    }
    actual_bytes = 0
    snapshot_text: dict[str, str] = {}
    for source in sources:
        snapshot = source.get("snapshot", "")
        path = snapshot_dir / snapshot
        if not path.is_file():
            errors.append(prefix + f"missing snapshot {snapshot}")
            continue
        payload = path.read_bytes()
        record = provenance_by_snapshot.get(snapshot)
        digest = hashlib.sha256(payload).hexdigest()
        if record is None:
            errors.append(prefix + f"missing provenance for {snapshot}")
        elif record.get("sha256") != digest:
            errors.append(prefix + f"snapshot hash mismatch for {snapshot}")
        try:
            snapshot_text[snapshot] = payload.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(prefix + f"snapshot is not UTF-8: {snapshot}")
            continue
        if source.get("role") == "manual_chapter":
            actual_bytes += len(payload)

    declared_bytes = profile.get("nonlicense_bytes")
    if actual_bytes < MIN_MANUAL_BYTES:
        errors.append(prefix + f"manual body is only {actual_bytes} bytes")
    if declared_bytes != actual_bytes:
        errors.append(
            prefix
            + f"nonlicense_bytes declares {declared_bytes}, actual is {actual_bytes}"
        )

    chapter_snapshots = {source["snapshot"] for source in chapters}
    readme_claims = 0
    for claim in project.get("supported", []):
        snapshot = claim.get("source")
        if snapshot not in chapter_snapshots:
            errors.append(prefix + f"claim uses non-manual source {snapshot}")
            continue
        repo_path = next(
            source["path"]
            for source in chapters
            if source["snapshot"] == snapshot
        )
        if README_RE.search(repo_path):
            readme_claims += 1
        needle = claim.get("needle", "")
        if not needle or needle not in snapshot_text.get(snapshot, ""):
            errors.append(prefix + f"unresolved claim needle in {snapshot}")

    if readme_claims:
        errors.append(prefix + "README supplies operational evidence")
    if profile.get("readme_operational_claims") != readme_claims:
        errors.append(prefix + "README claim count does not match the corpus")

    required_slots = {
        "task",
        "prerequisites",
        "inputs",
        "steps",
        "success",
        "recovery",
        "side_effects",
        "idempotency",
        "retry",
        "termination",
    }
    supported_slots = {
        slot
        for claim in project.get("supported", [])
        for slot in claim.get("slots", [])
    }
    unknown_slots = supported_slots - required_slots
    if unknown_slots:
        errors.append(prefix + f"unknown evidence slots: {sorted(unknown_slots)}")
    if project.get("expected_outcome") == "release_ready":
        missing_slots = required_slots - supported_slots
        if missing_slots:
            errors.append(prefix + f"release_ready misses {sorted(missing_slots)}")
    elif supported_slots == required_slots:
        errors.append(prefix + "evidence_blocked has no unsupported slot")
    if not project.get("missing"):
        errors.append(prefix + "missing evidence must be stated explicitly")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parent / "round-1" / "manifest.json",
    )
    parser.add_argument("--source-root", type=Path)
    args = parser.parse_args()

    manifest_path = args.manifest.resolve()
    source_root = (
        args.source_root.resolve()
        if args.source_root
        else manifest_path.parent / "sources"
    )
    manifest = load_manifest(manifest_path)
    errors = [
        error
        for project in manifest["projects"]
        for error in validate_project(project, source_root)
    ]
    result = {
        "schema_version": "docops/manual-corpus-validation/v1",
        "manifest": str(manifest_path),
        "projects": len(manifest["projects"]),
        "status": "failed" if errors else "passed",
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
