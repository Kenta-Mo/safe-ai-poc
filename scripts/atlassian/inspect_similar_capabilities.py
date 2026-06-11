#!/usr/bin/env python3
"""
Inspect existing scripts/docs for reusable capabilities before implementation.

This keeps F-011 work from rebuilding logic that already exists in the POC.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import common as ac


TARGET_FILES = [
    "scripts/atlassian/common.py",
    "scripts/atlassian/process_ai_work_items.py",
    "scripts/atlassian/structure_review_instructions.py",
    "scripts/atlassian/review_ai_draft_backlog.py",
    "scripts/atlassian/register_ai_draft_backlog.py",
    "scripts/atlassian/register_f010_stories.py",
    "scripts/atlassian/register_f011_stories.py",
    "scripts/atlassian/jira_comment.py",
    "scripts/atlassian/jira_transition.py",
    "scripts/atlassian/complete_ai_work_items.py",
    "docs/3_feature_list.md",
]

CAPABILITY_KEYWORDS = {
    "jira_api": ["request_json", "atlassian_auth_header", "atlassian_base_url"],
    "status_policy": ["JIRA_STATUS", "review_status", "recommended_action", "statusHistory"],
    "comment_ingestion": ["comment", "latestUserComment", "bodyText", "issue_comments"],
    "instruction_structuring": ["instructionType", "recommendedUpdateHint", "structure_item"],
    "jira_description": ["adf_doc", "paragraph", "description", "acceptance_criteria"],
    "jira_update": ["PUT", "transition", "jira_comment", "update_story", "update_feature"],
    "story_registration": ["register_f010", "register_f011", "Story ID", "Relates"],
}


def read_file(path: str) -> str:
    file = Path(path)
    if not file.exists():
        return ""
    return ac.read_utf8(file)


def matching_lines(path: str, text: str, keywords: list[str]) -> list[dict[str, Any]]:
    matches = []
    for index, line in enumerate(text.splitlines(), start=1):
        if any(keyword.lower() in line.lower() for keyword in keywords):
            matches.append({"line": index, "text": line.strip()[:220]})
    return matches[:12]


def inspect_capabilities() -> list[dict[str, Any]]:
    results = []
    for capability, keywords in CAPABILITY_KEYWORDS.items():
        files = []
        for path in TARGET_FILES:
            text = read_file(path)
            if not text:
                continue
            matches = matching_lines(path, text, keywords)
            if matches:
                files.append({"path": path, "matches": matches})
        results.append(
            {
                "capability": capability,
                "keywords": keywords,
                "reusable": bool(files),
                "files": files,
            }
        )
    return results


def main() -> int:
    ac.load_dotenv()
    output_file = Path(ac.env("SIMILAR_CAPABILITIES_FILE", "tmp/similar_capabilities.json"))
    result = {
        "totalCapabilities": len(CAPABILITY_KEYWORDS),
        "capabilities": inspect_capabilities(),
    }
    ac.write_json(output_file, result)
    ac.print_json(result)
    return 0


if __name__ == "__main__":
    ac.configure_stdio()
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
