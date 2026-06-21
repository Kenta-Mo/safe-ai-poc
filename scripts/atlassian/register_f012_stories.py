#!/usr/bin/env python3
"""
Register or update F-012 Stories from docs/3_feature_list.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import common as ac


FEATURE_KEY = "SCRUM-19"
FEATURE_TITLE = "F-012 AI変換からBacklog Readyまでの根拠を追跡できる"
STORY_ISSUE_TYPE_ID = "10004"

USM_SOURCE_MAPPING = {
    "S-012-001": {
        "activity": "PIプラン準備",
        "task": "USM更新 / Feature整理",
        "story": "AI / 連携スクリプトとして、Jira課題がどのUSM要素から作られたか説明したい",
    },
    "S-012-002": {
        "activity": "PIプランニング / Backlog Refinement",
        "task": "Draft Plan Review / Story分解",
        "story": "PO / SMとして、AI草案と人の判断を分けて確認したい",
    },
    "S-012-003": {
        "activity": "Backlog Refinement",
        "task": "優先順位確認 / Backlog Ready判定",
        "story": "SMとして、Backlog Readyになった根拠とタイミングを後から確認したい",
    },
    "S-012-004": {
        "activity": "PIプランニング / Iteration Plan",
        "task": "ストーリーのiteration配置 / タスク分解",
        "story": "PO / SM / エンジニアとして、計画、レビュー、実装の単位を横断して追跡したい",
    },
    "S-012-005": {
        "activity": "I&A",
        "task": "定量評価 / 改善バックログ登録",
        "story": "PO / SM / 業務担当者として、変換品質や修正量を振り返り、POC評価に使いたい",
    },
}


def parse_f012_stories(source_file: Path) -> list[dict[str, str]]:
    markdown = ac.read_utf8(source_file)
    stories: list[dict[str, str]] = []
    in_f012 = False
    for line in markdown.splitlines():
        if line.startswith("### F-012:"):
            in_f012 = True
            continue
        if in_f012 and line.startswith("---"):
            break
        if not in_f012 or not re.match(r"^\| S-012-\d{3} \|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        stories.append(
            {
                "story_id": cells[0],
                "summary": cells[1],
                "role": cells[2],
                "purpose": cells[3],
                "acceptance_criteria": cells[4],
            }
        )
    if not stories:
        raise RuntimeError(f"No F-012 stories found in {source_file}")
    return stories


def issue_status(base_url: str, auth_header: str, issue_key: str) -> str | None:
    issue = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}?fields=status",
        auth_header,
    )
    return issue.get("fields", {}).get("status", {}).get("name")


def jira_description(
    story: dict[str, str],
    source_file: Path,
    jira_status: str | None = None,
) -> dict[str, Any]:
    source_mapping = USM_SOURCE_MAPPING.get(story["story_id"], {})
    return ac.adf_doc(
        [
            ac.paragraph("JiraレビューStatus: Jira実Statusを正として判定"),
            ac.paragraph(f"現在のJira実Status: {jira_status or '未登録'}"),
            ac.paragraph(f"POCレビューStatus: {ac.review_status_from_jira_status(jira_status)}"),
            ac.paragraph(
                f"recommendedAction: {ac.recommended_action_from_jira_status(jira_status)}"
            ),
            ac.paragraph(f"Story ID: {story['story_id']}"),
            ac.paragraph(f"Related Feature: {FEATURE_KEY} / {FEATURE_TITLE}"),
            ac.paragraph(f"Role: {story['role']}"),
            ac.paragraph(f"目的: {story['purpose']}"),
            ac.heading("Story"),
            ac.paragraph(story["summary"]),
            ac.heading("受け入れ基準"),
            ac.bullet_list([story["acceptance_criteria"]]),
            ac.heading("トレーサビリティ"),
            ac.bullet_list(
                [
                    f"Source: {source_file.as_posix()}",
                    f"USM Activity: {source_mapping.get('activity', '未設定')}",
                    f"USM Task: {source_mapping.get('task', '未設定')}",
                    f"USM Story: {source_mapping.get('story', story['summary'])}",
                    "Generated for F-012 story decomposition.",
                    f"Linked to {FEATURE_KEY} by Relates issue link.",
                ]
            ),
        ]
    )


def existing_story(
    base_url: str,
    auth_header: str,
    project_key: str,
    story_id: str,
) -> dict[str, Any] | None:
    payload = {
        "jql": f'project = "{project_key}" AND summary ~ "{story_id}" ORDER BY created DESC',
        "fields": ["summary", "status", "issuelinks"],
        "maxResults": 20,
    }
    data = ac.request_json("POST", f"{base_url}/rest/api/3/search/jql", auth_header, payload)
    for issue in data.get("issues", []):
        if issue["fields"]["summary"].startswith(story_id):
            return issue
    return None


def linked_to_feature(issue: dict[str, Any]) -> bool:
    for link in issue.get("fields", {}).get("issuelinks", []):
        outward = link.get("outwardIssue", {}).get("key")
        inward = link.get("inwardIssue", {}).get("key")
        if outward == FEATURE_KEY or inward == FEATURE_KEY:
            return True
    return False


def link_to_feature(base_url: str, auth_header: str, issue_key: str) -> None:
    payload = {
        "type": {"name": "Relates"},
        "inwardIssue": {"key": FEATURE_KEY},
        "outwardIssue": {"key": issue_key},
    }
    ac.request_json("POST", f"{base_url}/rest/api/3/issueLink", auth_header, payload)


def update_story(
    base_url: str,
    auth_header: str,
    issue_key: str,
    story: dict[str, str],
    source_file: Path,
) -> None:
    payload = {
        "fields": {
            "summary": f"{story['story_id']} {story['summary']}"[:255],
            "description": jira_description(
                story,
                source_file,
                issue_status(base_url, auth_header, issue_key),
            ),
            "labels": ["ai-poc", "ai-draft", "f-012", "traceability-story"],
        }
    }
    ac.request_json("PUT", f"{base_url}/rest/api/3/issue/{issue_key}", auth_header, payload)


def create_story(
    base_url: str,
    auth_header: str,
    project_key: str,
    story: dict[str, str],
    source_file: Path,
) -> str:
    payload = {
        "fields": {
            "project": {"key": project_key},
            "issuetype": {"id": STORY_ISSUE_TYPE_ID},
            "summary": f"{story['story_id']} {story['summary']}"[:255],
            "description": jira_description(story, source_file, "To Do"),
            "labels": ["ai-poc", "ai-draft", "f-012", "traceability-story"],
        }
    }
    created = ac.request_json("POST", f"{base_url}/rest/api/3/issue", auth_header, payload)
    return created["key"]


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    project_key = ac.env("JIRA_PROJECT_KEY", "SCRUM")
    source_file = Path(ac.env("AI_DRAFT_SOURCE_FILE", "docs/3_feature_list.md"))
    result_file = Path(ac.env("F012_STORY_RESULT_FILE", "tmp/jira_f012_story_registration.json"))

    result: dict[str, Any] = {
        "feature": FEATURE_KEY,
        "created": [],
        "updatedExisting": [],
        "linkedExisting": [],
    }

    for story in parse_f012_stories(source_file):
        existing = existing_story(base_url, auth, project_key, story["story_id"])
        if existing:
            issue_key = existing["key"]
            update_story(base_url, auth, issue_key, story, source_file)
            result["updatedExisting"].append(
                {
                    "storyId": story["story_id"],
                    "key": issue_key,
                    "summary": f"{story['story_id']} {story['summary']}",
                    "url": f"{base_url}/browse/{issue_key}",
                }
            )
            if not linked_to_feature(existing):
                link_to_feature(base_url, auth, issue_key)
                result["linkedExisting"].append({"storyId": story["story_id"], "key": issue_key})
            continue

        issue_key = create_story(base_url, auth, project_key, story, source_file)
        link_to_feature(base_url, auth, issue_key)
        result["created"].append(
            {
                "storyId": story["story_id"],
                "key": issue_key,
                "summary": f"{story['story_id']} {story['summary']}",
                "url": f"{base_url}/browse/{issue_key}",
            }
        )

    ac.write_json(result_file, result)
    ac.print_json(result)
    return 0


if __name__ == "__main__":
    ac.configure_stdio()
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
