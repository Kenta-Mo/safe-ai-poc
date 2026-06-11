#!/usr/bin/env python3
"""
Find Jira issues whose status is AI作業中 and collect their comments.

This is the polling/manual trigger entry point for AI work. A scheduler can run
this script periodically, or it can be run by hand during the POC.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import common as ac


TARGET_JIRA_STATUS = "AI作業中"


def search_ai_work_items(base_url: str, auth: str, project_key: str) -> list[dict[str, Any]]:
    jql = (
        f'project = "{project_key}" '
        f'AND status = "{TARGET_JIRA_STATUS}" '
        'AND labels = ai-draft '
        "ORDER BY updated ASC"
    )
    payload = {
        "jql": jql,
        "fields": ["summary", "description", "labels", "status", "updated", "issuetype"],
        "maxResults": 100,
    }
    data = ac.request_json("POST", f"{base_url}/rest/api/3/search/jql", auth, payload)
    return data.get("issues", [])


def issue_comments(base_url: str, auth: str, issue_key: str) -> list[dict[str, Any]]:
    data = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}/comment?orderBy=created&maxResults=100",
        auth,
    )
    comments: list[dict[str, Any]] = []
    for comment in data.get("comments", []):
        author = comment.get("author", {})
        comments.append(
            {
                "id": comment.get("id"),
                "author": author.get("displayName"),
                "created": comment.get("created"),
                "updated": comment.get("updated"),
                "bodyText": "\n".join(ac.adf_text(comment.get("body"))),
            }
        )
    return comments


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    project_key = ac.env("JIRA_PROJECT_KEY", "SCRUM")
    result_file = Path(ac.env("AI_WORK_ITEMS_RESULT_FILE", "tmp/jira_ai_work_items.json"))

    items: list[dict[str, Any]] = []
    for issue in search_ai_work_items(base_url, auth, project_key):
        fields = issue.get("fields", {})
        comments = issue_comments(base_url, auth, issue["key"])
        latest_user_comment = next(
            (
                comment
                for comment in reversed(comments)
                if comment.get("bodyText") and not str(comment.get("bodyText")).startswith("対応")
            ),
            None,
        )
        items.append(
            {
                "key": issue["key"],
                "summary": fields.get("summary"),
                "issueType": fields.get("issuetype", {}).get("name"),
                "jiraStatus": fields.get("status", {}).get("name"),
                "pocReviewStatus": ac.review_status_from_jira_status(
                    fields.get("status", {}).get("name")
                ),
                "reviewStatus": ac.review_status_from_jira_status(
                    fields.get("status", {}).get("name")
                ),
                "recommendedAction": ac.recommended_action_from_jira_status(
                    fields.get("status", {}).get("name")
                ),
                "updated": fields.get("updated"),
                "labels": fields.get("labels", []),
                "descriptionText": "\n".join(ac.adf_text(fields.get("description"))),
                "statusHistory": ac.issue_status_history(base_url, auth, issue["key"]),
                "latestUserComment": latest_user_comment,
                "comments": comments,
                "url": f"{base_url}/browse/{issue['key']}",
            }
        )

    result = {
        "projectKey": project_key,
        "triggerStatus": TARGET_JIRA_STATUS,
        "total": len(items),
        "items": items,
    }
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
