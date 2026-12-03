import json
from pathlib import Path

import pytest

from docops_lint import (
    DEFAULT_CONFIG,
    lint_paths,
    lint_text,
    load_config,
    main,
    merge_config,
)


def issue_types(text: str, publish_target: str = "internal") -> set[str]:
    return {issue["type"] for issue in lint_text(text, publish_target)}


@pytest.mark.parametrize("marker", ["TBD", "[待确认]", "待补充", "骨架版"])
def test_lint_text_detects_explicit_unresolved_markers(marker):
    issues = lint_text(f"状态：{marker}", "internal", stage="release")

    assert any(
        issue["rule_id"] == "DOC001"
        and issue["type"] == "UNRESOLVED_MARKER"
        and issue["severity"] == "blocker"
        for issue in issues
    )


@pytest.mark.parametrize("claim", ["亲测可用", "实测通过", "我们验证过"])
def test_lint_text_detects_self_proof_claims(claim):
    assert "SELF_PROOF" in issue_types(claim)


def test_lint_text_reports_emoji_as_info():
    issues = lint_text("部署完成 🚀", "internal")

    assert len(issues) == 1
    assert issues[0]["rule_id"] == "DOC003"
    assert issues[0]["type"] == "EMOJI"
    assert issues[0]["severity"] == "info"
    assert issues[0]["line"] == 1


@pytest.mark.parametrize(
    "text,expected_type",
    [
        ("访问 https://service.bytedance.net", "INTERNAL_DOMAIN"),
        ("access_token=secret", "INTERNAL_TOKEN"),
    ],
)
def test_lint_text_blocks_public_internal_information(text, expected_type):
    assert expected_type in issue_types(text, "public")
    assert expected_type not in issue_types(text, "internal")


def test_lint_text_warns_about_placeholder_links():
    assert "LINK_PLACEHOLDER" in issue_types("参见 https://example.com/...")


def test_lint_text_allows_clean_content():
    assert lint_text("# 安装\n\n运行 `tool init`。", "public") == []


def test_lint_text_does_not_treat_policy_description_as_unresolved_marker():
    assert "TBD" not in issue_types("发布前汇总所有待确认项。")


@pytest.mark.parametrize(
    "text",
    [
        "已具备 XX 权限",
        "1. 第一步：...",
        "A：",
    ],
)
def test_lint_text_detects_content_placeholders(text):
    assert "CONTENT_PLACEHOLDER" in issue_types(text)


def test_main_accepts_directory_input(monkeypatch, tmp_path: Path, capsys):
    (tmp_path / "clean.md").write_text("# Clean\n", encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv",
        ["docops_lint.py", "--input", str(tmp_path)],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 0
    assert "clean.md" in capsys.readouterr().out


def test_lint_paths_respects_exclude_patterns(tmp_path: Path):
    (tmp_path / "included.md").write_text("TBD\n", encoding="utf-8")
    excluded = tmp_path / "generated"
    excluded.mkdir()
    (excluded / "ignored.md").write_text("TBD\n", encoding="utf-8")

    report = lint_paths(
        tmp_path,
        "internal",
        DEFAULT_CONFIG,
        ["generated/**"],
        stage="release",
    )

    assert report["scanned_files"] == ["included.md"]
    assert report["blocker_count"] == 1
    assert report["issues"][0]["path"] == "included.md"


def test_merge_config_can_disable_rule_and_change_severity():
    config = merge_config(
        DEFAULT_CONFIG,
        {
            "rules": {
                "DOC001": {"enabled": False},
                "DOC003": {"severity": "info"},
            }
        },
    )

    assert lint_text("TBD", "internal", config) == []
    assert lint_text("🚀", "internal", config)[0]["severity"] == "info"


def test_lint_text_applies_custom_rule():
    config = merge_config(
        DEFAULT_CONFIG,
        {
            "custom_rules": [
                {
                    "id": "TEAM001",
                    "type": "FORBIDDEN_TERM",
                    "pattern": "legacy-name",
                    "severity": "warn",
                    "publish_targets": ["public"],
                }
            ]
        },
    )

    assert lint_text("legacy-name", "internal", config) == []
    issue = lint_text("legacy-name", "public", config)[0]
    assert issue["rule_id"] == "TEAM001"


def test_load_config_rejects_non_object(tmp_path: Path):
    config_path = tmp_path / "lint.json"
    config_path.write_text("[]", encoding="utf-8")

    with pytest.raises(ValueError, match="JSON object"):
        load_config(config_path)


def test_load_config_rejects_invalid_custom_rule_severity(tmp_path: Path):
    config_path = tmp_path / "lint.json"
    config_path.write_text(
        json.dumps(
            {
                "custom_rules": [
                    {
                        "id": "TEAM001",
                        "pattern": "legacy",
                        "severity": "critical",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="invalid severity"):
        load_config(config_path)


def test_main_emits_machine_readable_json(monkeypatch, tmp_path: Path, capsys):
    document = tmp_path / "draft.md"
    document.write_text("[待确认]\n", encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv",
        [
            "docops_lint.py",
            "--input",
            str(document),
            "--format",
            "json",
            "--stage",
            "release",
        ],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    report = json.loads(capsys.readouterr().out)
    assert exc_info.value.code == 2
    assert report["schema_version"] == "docops/lint-report/v1"
    assert report["issues"][0]["rule_id"] == "DOC001"


def test_main_discovers_config_in_input_directory(
    monkeypatch, tmp_path: Path, capsys
):
    (tmp_path / "draft.md").write_text("TBD\n", encoding="utf-8")
    (tmp_path / ".docops-lint.json").write_text(
        json.dumps({"rules": {"DOC001": {"enabled": False}}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "docops_lint.py",
            "--input",
            str(tmp_path),
            "--format",
            "json",
        ],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 0
    assert json.loads(capsys.readouterr().out)["issues"] == []


@pytest.mark.parametrize(
    "stage,expected",
    [
        ("draft", "info"),
        ("review", "warn"),
        ("release", "blocker"),
    ],
)
def test_lint_text_changes_unresolved_marker_severity_by_stage(
    stage, expected
):
    issue = lint_text("[待确认]", "internal", stage=stage)[0]

    assert issue["severity"] == expected


def test_lint_text_records_reasoned_suppression():
    suppressed = []
    text = (
        '<!-- docops-ignore DOC003 reason="product status icon" -->\n'
        "Ready 🚀"
    )

    issues = lint_text(
        text,
        "internal",
        stage="review",
        suppressed=suppressed,
    )

    assert issues == []
    assert suppressed == [
        {
            "path": None,
            "line": 2,
            "rule_id": "DOC003",
            "reason": "product status icon",
        }
    ]


def test_lint_text_does_not_suppress_sensitive_information():
    text = (
        '<!-- docops-ignore DOC004 reason="example credential" -->\n'
        "access_token=secret"
    )

    issues = lint_text(text, "public", stage="draft")

    assert issues[0]["rule_id"] == "DOC004"
    assert issues[0]["severity"] == "blocker"


def test_lint_text_allows_builtin_pattern_override():
    config = merge_config(
        DEFAULT_CONFIG,
        {
            "rules": {
                "DOC002": {
                    "pattern": "verified by CI",
                    "severity": "warn",
                }
            }
        },
    )

    assert lint_text("亲测可用", "internal", config) == []
    assert lint_text("verified by CI", "internal", config)[0][
        "rule_id"
    ] == "DOC002"


def test_lint_text_applies_rule_path_exclusion():
    config = merge_config(
        DEFAULT_CONFIG,
        {"rules": {"DOC002": {"exclude": ["generated/**"]}}},
    )

    assert lint_text(
        "亲测可用",
        "internal",
        config,
        file_path="generated/reference.md",
    ) == []
