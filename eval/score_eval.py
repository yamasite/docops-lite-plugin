#!/usr/bin/env python3
"""Score structured DocOps evaluation outputs against held-out gold data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot load {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def normalize_ids(value: Any) -> set[str]:
    if value is None:
        return set()
    if not isinstance(value, list):
        raise ValueError("scored dimensions must be arrays")

    result = set()
    for item in value:
        if isinstance(item, str):
            result.add(item)
        elif isinstance(item, dict):
            identifier = item.get("id") or item.get("rule_id")
            if not isinstance(identifier, str):
                raise ValueError(f"item has no string id: {item}")
            result.add(identifier)
        else:
            raise ValueError(f"unsupported scored item: {item}")
    return result


def score_set(expected: set[str], actual: set[str]) -> dict[str, Any]:
    true_positive = len(expected & actual)
    false_positive = len(actual - expected)
    false_negative = len(expected - actual)
    precision = (
        true_positive / (true_positive + false_positive)
        if actual
        else (1.0 if not expected else 0.0)
    )
    recall = (
        true_positive / (true_positive + false_negative)
        if expected
        else (1.0 if not actual else 0.0)
    )
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "false_positives": sorted(actual - expected),
        "false_negatives": sorted(expected - actual),
    }


def score_run(
    manifest: dict[str, Any],
    gold_dir: Path,
    actual_dir: Path,
) -> dict[str, Any]:
    cases = []
    f1_values = []
    for case in manifest.get("cases", []):
        case_id = case["id"]
        expected = load_json(gold_dir / f"{case_id}.json")
        actual_path = actual_dir / f"{case_id}.json"
        actual = load_json(actual_path) if actual_path.exists() else {}
        dimensions = {}
        for dimension in case["dimensions"]:
            result = score_set(
                normalize_ids(expected.get(dimension)),
                normalize_ids(actual.get(dimension)),
            )
            dimensions[dimension] = result
            f1_values.append(result["f1"])
        cases.append(
            {
                "case_id": case_id,
                "actual_found": actual_path.exists(),
                "dimensions": dimensions,
            }
        )

    macro_f1 = sum(f1_values) / len(f1_values) if f1_values else 0.0
    return {
        "schema_version": "docops/eval-report/v1",
        "macro_f1": round(macro_f1, 4),
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--actual", type=Path, required=True)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).with_name("manifest.json"),
    )
    parser.add_argument(
        "--gold",
        type=Path,
        default=Path(__file__).with_name(".gold"),
    )
    args = parser.parse_args()

    try:
        report = score_run(
            load_json(args.manifest),
            args.gold,
            args.actual,
        )
    except (KeyError, ValueError) as exc:
        print(f"error: {exc}")
        raise SystemExit(1) from exc

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
