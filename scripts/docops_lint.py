#!/usr/bin/env python3
"""Stage-aware deterministic lint for DocOps Lite documents."""

from __future__ import annotations

import argparse
import copy
import fnmatch
import json
import re
from pathlib import Path
from typing import Any, Iterable, Optional


STAGES = ("draft", "review", "release")
SEVERITIES = {"blocker", "warn", "info"}

DEFAULT_CONFIG: dict[str, Any] = {
    "include_extensions": [".md", ".mdx"],
    "exclude": [
        ".git/**",
        "**/.git/**",
        "node_modules/**",
        "**/node_modules/**",
        "dist/**",
        "build/**",
        "__pycache__/**",
        "**/__pycache__/**",
    ],
    "rules": {
        "DOC001": {
            "enabled": True,
            "severity_by_stage": {
                "draft": "info",
                "review": "warn",
                "release": "blocker",
            },
        },
        "DOC002": {
            "enabled": True,
            "severity_by_stage": {
                "draft": "warn",
                "review": "warn",
                "release": "warn",
            },
        },
        "DOC003": {
            "enabled": True,
            "severity_by_stage": {
                "draft": "info",
                "review": "info",
                "release": "info",
            },
        },
        "DOC004": {"enabled": True, "severity": "blocker"},
        "DOC005": {"enabled": True, "severity": "blocker"},
        "DOC006": {
            "enabled": True,
            "severity_by_stage": {
                "draft": "warn",
                "review": "warn",
                "release": "blocker",
            },
        },
        "DOC007": {
            "enabled": True,
            "severity_by_stage": {
                "draft": "info",
                "review": "warn",
                "release": "blocker",
            },
        },
    },
    "public_forbidden_domains": [
        "byted.org",
        "bytedance.net",
        "tiktok.row.net",
    ],
    "custom_rules": [],
}

RULES = {
    "DOC001": {
        "type": "UNRESOLVED_MARKER",
        "confidence": "high",
        "pattern": re.compile(
            r"\bTBD\b|\[待确认\]|待补充(?:$|[：:，,。；;\s])|"
            r"骨架版(?:$|[：:，,。；;\s])"
        ),
    },
    "DOC002": {
        "type": "SELF_PROOF",
        "confidence": "medium",
        "pattern": re.compile(
            r"亲测|实测|我验证过|我们验证过|已完全确认"
        ),
    },
    "DOC003": {
        "type": "EMOJI",
        "confidence": "low",
        "pattern": re.compile(r"[\u2600-\u27BF\U0001F300-\U0001FAFF]"),
    },
    "DOC004": {
        "type": "INTERNAL_TOKEN",
        "confidence": "high",
        "pattern": re.compile(
            r"(?:access[_-]?token|app[_-]?secret|token)\s*[:=]\s*[^\s`]+|"
            r"(?:AIME_|IRIS_)[A-Za-z0-9_-]+",
            re.IGNORECASE,
        ),
    },
    "DOC006": {
        "type": "LINK_PLACEHOLDER",
        "confidence": "high",
        "pattern": re.compile(
            r"https?://[^\s)]*(?:example\.com|\.\.\.)[^\s)]*"
        ),
    },
    "DOC007": {
        "type": "CONTENT_PLACEHOLDER",
        "confidence": "medium",
        "pattern": re.compile(
            r"\bX{2,}\b|(?:：|:)\s*(?:\.{3}|…+)\s*$|^\s*A[：:]\s*$"
        ),
    },
}

SUPPRESSION_PATTERN = re.compile(
    r'<!--\s*docops-ignore\s+([A-Z0-9_,\s-]+)\s+reason="([^"]+)"\s*-->'
)


def merge_config(
    base: dict[str, Any], override: dict[str, Any]
) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if key == "rules" and isinstance(value, dict):
            for rule_id, settings in value.items():
                current = merged["rules"].setdefault(rule_id, {})
                if not isinstance(settings, dict):
                    raise ValueError(f"rules.{rule_id} must be an object")
                current.update(settings)
        else:
            merged[key] = value
    return merged


def validate_severity(value: str, label: str) -> None:
    if value not in SEVERITIES:
        raise ValueError(f"invalid severity for {label}: {value}")


def validate_config(config: dict[str, Any]) -> None:
    for field in ("include_extensions", "exclude", "public_forbidden_domains"):
        value = config.get(field)
        if not isinstance(value, list) or not all(
            isinstance(item, str) for item in value
        ):
            raise ValueError(f"{field} must be an array of strings")

    rules = config.get("rules")
    if not isinstance(rules, dict):
        raise ValueError("rules must be an object")
    for rule_id, settings in rules.items():
        if rule_id not in DEFAULT_CONFIG["rules"]:
            raise ValueError(f"unknown built-in rule: {rule_id}")
        if not isinstance(settings, dict):
            raise ValueError(f"rules.{rule_id} must be an object")
        if "severity" in settings:
            validate_severity(settings["severity"], rule_id)
        for stage, severity in settings.get("severity_by_stage", {}).items():
            if stage not in STAGES:
                raise ValueError(f"invalid stage for {rule_id}: {stage}")
            validate_severity(severity, f"{rule_id}.{stage}")
        if "pattern" in settings:
            try:
                re.compile(settings["pattern"])
            except (TypeError, re.error) as exc:
                raise ValueError(f"invalid pattern for {rule_id}") from exc

    custom_rules = config.get("custom_rules")
    if not isinstance(custom_rules, list):
        raise ValueError("custom_rules must be an array")
    custom_ids = set()
    for custom in custom_rules:
        if not isinstance(custom, dict):
            raise ValueError("each custom rule must be an object")
        if not isinstance(custom.get("id"), str):
            raise ValueError("each custom rule requires a string id")
        if custom["id"] in DEFAULT_CONFIG["rules"] or custom["id"] in custom_ids:
            raise ValueError(f"duplicate rule id: {custom['id']}")
        custom_ids.add(custom["id"])
        try:
            re.compile(custom["pattern"])
        except (KeyError, TypeError, re.error) as exc:
            raise ValueError(f"invalid custom rule: {custom}") from exc
        if "severity" in custom:
            validate_severity(custom["severity"], custom["id"])
        for stage, severity in custom.get("severity_by_stage", {}).items():
            if stage not in STAGES:
                raise ValueError(f"invalid stage for {custom['id']}: {stage}")
            validate_severity(severity, f"{custom['id']}.{stage}")


def load_config(path: Optional[Path]) -> dict[str, Any]:
    if path is None:
        return copy.deepcopy(DEFAULT_CONFIG)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot load config {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"config must contain a JSON object: {path}")
    config = merge_config(DEFAULT_CONFIG, raw)
    validate_config(config)
    return config


def discover_config(input_path: Path) -> Optional[Path]:
    root = input_path if input_path.is_dir() else input_path.parent
    candidate = root / ".docops-lint.json"
    return candidate if candidate.is_file() else None


def path_matches(path: Optional[str], patterns: Iterable[str]) -> bool:
    if path is None:
        return False
    return any(
        fnmatch.fnmatch(path, pattern) or Path(path).match(pattern)
        for pattern in patterns
    )


def rule_applies(
    settings: dict[str, Any],
    stage: str,
    file_path: Optional[str],
) -> bool:
    if not settings.get("enabled", True):
        return False
    if stage not in settings.get("stages", STAGES):
        return False
    includes = settings.get("include", [])
    excludes = settings.get("exclude", [])
    if includes and not path_matches(file_path, includes):
        return False
    return not excludes or not path_matches(file_path, excludes)


def rule_severity(
    settings: dict[str, Any],
    stage: str,
    default: str = "warn",
) -> str:
    severity = settings.get(
        "severity",
        settings.get("severity_by_stage", {}).get(stage, default),
    )
    validate_severity(severity, stage)
    return severity


def rule_pattern(
    settings: dict[str, Any],
    default: re.Pattern[str],
) -> re.Pattern[str]:
    value = settings.get("pattern")
    if value is None:
        return default
    flags = re.IGNORECASE if settings.get("ignore_case") else 0
    return re.compile(value, flags)


def add_issue(
    issues: list[dict[str, Any]],
    *,
    path: Optional[str],
    line: int,
    rule_id: str,
    issue_type: str,
    severity: str,
    confidence: str,
    snippet: str,
) -> None:
    issues.append(
        {
            "path": path,
            "line": line,
            "rule_id": rule_id,
            "type": issue_type,
            "severity": severity,
            "confidence": confidence,
            "snippet": snippet.strip()[:200],
        }
    )


def parse_suppressions(line: str) -> tuple[dict[str, str], str]:
    suppressions: dict[str, str] = {}
    for match in SUPPRESSION_PATTERN.finditer(line):
        for rule_id in re.findall(r"[A-Z][A-Z0-9_-]+", match.group(1)):
            suppressions[rule_id] = match.group(2)
    return suppressions, SUPPRESSION_PATTERN.sub("", line)


def lint_text(
    text: str,
    publish_target: str,
    config: Optional[dict[str, Any]] = None,
    file_path: Optional[str] = None,
    stage: str = "review",
    suppressed: Optional[list[dict[str, Any]]] = None,
) -> list[dict[str, Any]]:
    if stage not in STAGES:
        raise ValueError(f"invalid stage: {stage}")

    active_config = config or DEFAULT_CONFIG
    issues: list[dict[str, Any]] = []
    suppressed_items = suppressed if suppressed is not None else []
    pending_suppressions: dict[str, str] = {}
    domains = active_config.get("public_forbidden_domains", [])
    domain_pattern = (
        re.compile("|".join(re.escape(item) for item in domains), re.IGNORECASE)
        if domains
        else None
    )

    for line_number, original_line in enumerate(text.splitlines(), start=1):
        inline_suppressions, line = parse_suppressions(original_line)
        if not line.strip():
            pending_suppressions.update(inline_suppressions)
            continue
        line_suppressions = {**pending_suppressions, **inline_suppressions}
        pending_suppressions = {}

        for rule_id, rule in RULES.items():
            if rule_id in {"DOC004", "DOC005"}:
                continue
            settings = active_config.get("rules", {}).get(rule_id, {})
            pattern = rule_pattern(settings, rule["pattern"])
            if not rule_applies(settings, stage, file_path):
                continue
            if not pattern.search(line):
                continue
            if rule_id in line_suppressions:
                suppressed_items.append(
                    {
                        "path": file_path,
                        "line": line_number,
                        "rule_id": rule_id,
                        "reason": line_suppressions[rule_id],
                    }
                )
                continue
            add_issue(
                issues,
                path=file_path,
                line=line_number,
                rule_id=rule_id,
                issue_type=rule["type"],
                severity=rule_severity(settings, stage),
                confidence=rule["confidence"],
                snippet=line,
            )

        if publish_target == "public":
            token_rule = RULES["DOC004"]
            token_settings = active_config.get("rules", {}).get("DOC004", {})
            if (
                rule_applies(token_settings, stage, file_path)
                and rule_pattern(
                    token_settings, token_rule["pattern"]
                ).search(line)
            ):
                add_issue(
                    issues,
                    path=file_path,
                    line=line_number,
                    rule_id="DOC004",
                    issue_type=token_rule["type"],
                    severity=rule_severity(
                        token_settings, stage, "blocker"
                    ),
                    confidence=token_rule["confidence"],
                    snippet=line,
                )

            domain_settings = active_config.get("rules", {}).get("DOC005", {})
            if (
                rule_applies(domain_settings, stage, file_path)
                and domain_pattern
                and domain_pattern.search(line)
            ):
                add_issue(
                    issues,
                    path=file_path,
                    line=line_number,
                    rule_id="DOC005",
                    issue_type="INTERNAL_DOMAIN",
                    severity=rule_severity(
                        domain_settings, stage, "blocker"
                    ),
                    confidence="high",
                    snippet=line,
                )

        for custom in active_config.get("custom_rules", []):
            targets = custom.get("publish_targets", ["internal", "public"])
            if (
                publish_target not in targets
                or not rule_applies(custom, stage, file_path)
                or not re.search(
                    custom["pattern"],
                    line,
                    re.IGNORECASE if custom.get("ignore_case") else 0,
                )
            ):
                continue
            rule_id = custom["id"]
            if rule_id in line_suppressions:
                suppressed_items.append(
                    {
                        "path": file_path,
                        "line": line_number,
                        "rule_id": rule_id,
                        "reason": line_suppressions[rule_id],
                    }
                )
                continue
            add_issue(
                issues,
                path=file_path,
                line=line_number,
                rule_id=rule_id,
                issue_type=custom.get("type", "CUSTOM"),
                severity=rule_severity(custom, stage),
                confidence=custom.get("confidence", "project"),
                snippet=line,
            )

    return issues


def is_excluded(relative_path: str, patterns: Iterable[str]) -> bool:
    return path_matches(relative_path, patterns)


def collect_files(
    input_path: Path,
    include_extensions: Iterable[str],
    exclude_patterns: Iterable[str],
) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    if not input_path.is_dir():
        raise ValueError(f"input not found: {input_path}")

    extensions = set(include_extensions)
    files = []
    for path in input_path.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in extensions:
            continue
        relative = path.relative_to(input_path).as_posix()
        if not is_excluded(relative, exclude_patterns):
            files.append(path)
    return sorted(files)


def lint_paths(
    input_path: Path,
    publish_target: str,
    config: dict[str, Any],
    extra_excludes: Iterable[str] = (),
    stage: str = "review",
) -> dict[str, Any]:
    excludes = [*config.get("exclude", []), *extra_excludes]
    files = collect_files(
        input_path,
        config.get("include_extensions", [".md", ".mdx"]),
        excludes,
    )
    issues: list[dict[str, Any]] = []
    suppressions: list[dict[str, Any]] = []
    root = input_path if input_path.is_dir() else input_path.parent
    for path in files:
        display_path = path.relative_to(root).as_posix()
        issues.extend(
            lint_text(
                path.read_text(encoding="utf-8", errors="ignore"),
                publish_target,
                config,
                display_path,
                stage,
                suppressions,
            )
        )

    blockers = sum(issue["severity"] == "blocker" for issue in issues)
    return {
        "schema_version": "docops/lint-report/v1",
        "input": str(input_path),
        "publish_target": publish_target,
        "stage": stage,
        "scanned_files": [path.relative_to(root).as_posix() for path in files],
        "issue_count": len(issues),
        "blocker_count": blockers,
        "suppressed_count": len(suppressions),
        "issues": issues,
        "suppressions": suppressions,
    }


def render_text(report: dict[str, Any]) -> str:
    lines = [
        "# DocOps Lite Lint Report",
        f"- input: {report['input']}",
        f"- publish_target: {report['publish_target']}",
        f"- stage: {report['stage']}",
        f"- scanned_files: {len(report['scanned_files'])}",
        f"- files: {', '.join(report['scanned_files']) or '-'}",
        (
            f"- issues: {report['issue_count']} "
            f"(blockers: {report['blocker_count']})"
        ),
        f"- suppressions: {report['suppressed_count']}",
        "",
    ]
    if not report["issues"]:
        return "\n".join([*lines, "未发现问题。"])

    lines.extend(
        [
            "| 严重度 | 置信度 | 规则 ID | 类型 | 文件 | 行号 | 片段 |",
            "|---|---|---|---|---|---:|---|",
        ]
    )
    for issue in report["issues"]:
        snippet = issue["snippet"].replace("|", "\\|")
        lines.append(
            f"| {issue['severity']} | {issue['confidence']} | "
            f"{issue['rule_id']} | {issue['type']} | "
            f"{issue['path'] or '-'} | {issue['line']} | {snippet} |"
        )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", required=True, help="Markdown file or directory"
    )
    parser.add_argument(
        "--publish-target",
        default="internal",
        choices=["internal", "public"],
    )
    parser.add_argument("--stage", choices=STAGES, default="review")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--config", type=Path)
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Additional glob relative to the input directory; repeatable",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        input_path = Path(args.input)
        config = load_config(args.config or discover_config(input_path))
        report = lint_paths(
            input_path,
            args.publish_target,
            config,
            args.exclude,
            args.stage,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        raise SystemExit(1) from exc

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    raise SystemExit(2 if report["blocker_count"] else 0)


if __name__ == "__main__":
    main()
