#!/usr/bin/env python3
"""
Transition all AI work items to the review status after work is done.

The target issues are discovered dynamically from Jira status AI作業中. This
keeps the workflow from hard-coding a specific issue key such as SCRUM-23.
"""

from __future__ import annotations

import argparse
import sys
from typing import Any

import common as ac


SOURCE_STATUS = "AI作業中"
DEFAULT_TARGET_STATUS = "SM・POチェック"


def search_items(base_url: str, auth: str, project_key: str) -> list[dict[str, Any]]:
    payload = {
        "jql": (
            f'project = "{project_key}" '
            f'AND status = "{SOURCE_STATUS}" '
            'AND labels = ai-draft '
            "ORDER BY updated ASC"
        ),
        "fields": ["summary", "status", "issuetype"],
        "maxResults": 100,
    }
    data = ac.request_json("POST", f"{base_url}/rest/api/3/search/jql", auth, payload)
    return data.get("issues", [])


def transition_issue(base_url: str, auth: str, issue_key: str, target_status: str) -> str:
    transitions = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}/transitions",
        auth,
    ).get("transitions", [])
    transition = next(
        (
            item
            for item in transitions
            if item.get("to", {}).get("name") == target_status or item.get("name") == target_status
        ),
        None,
    )
    if not transition:
        available = [item.get("to", {}).get("name") for item in transitions]
        raise RuntimeError(
            f"Transition to {target_status} is unavailable for {issue_key}. Available: {available}"
        )
    ac.request_json(
        "POST",
        f"{base_url}/rest/api/3/issue/{issue_key}/transitions",
        auth,
        {"transition": {"id": transition["id"]}},
    )
    issue = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}?fields=status",
        auth,
    )
    return issue.get("fields", {}).get("status", {}).get("name")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--to", default=DEFAULT_TARGET_STATUS, help="Target Jira status name")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    project_key = ac.env("JIRA_PROJECT_KEY", "SCRUM")

    items = search_items(base_url, auth, project_key)
    result: dict[str, Any] = {
        "projectKey": project_key,
        "sourceStatus": SOURCE_STATUS,
        "targetStatus": args.to,
        "dryRun": args.dry_run,
        "total": len(items),
        "items": [],
    }

    for issue in items:
        fields = issue.get("fields", {})
        item = {
            "key": issue["key"],
            "summary": fields.get("summary"),
            "issueType": fields.get("issuetype", {}).get("name"),
            "from": fields.get("status", {}).get("name"),
            "to": args.to,
            "url": f"{base_url}/browse/{issue['key']}",
        }
        if not args.dry_run:
            item["actualStatus"] = transition_issue(base_url, auth, issue["key"], args.to)
        result["items"].append(item)

    ac.print_json(result)
    return 0


if __name__ == "__main__":
    ac.configure_stdio()
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
