#!/usr/bin/env python3
"""
Read Jira AI draft backlog review status.

The actual Jira workflow status is the source of truth. Description text is
only kept as a supplemental trace, because humans review on Jira status and
comments.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import common as ac


def extract_review_status(description: dict[str, Any] | None) -> str:
    if not description:
        return "AI草案"
    joined = "\n".join(ac.adf_text(description))
    match = re.search(r"JiraレビューStatus\s*[:：]\s*(.+)", joined)
    if not match:
        return "AI草案"
    status = match.group(1).strip()
    return status if status in ac.REVIEW_STATUSES else status


def extract_feature_id(summary: str, description: dict[str, Any] | None) -> str | None:
    match = re.match(r"^(F-\d{3})\b", summary)
    if match:
        return match.group(1)
    if description:
        joined = "\n".join(ac.adf_text(description))
        match = re.search(r"Feature ID\s*[:：]\s*(F-\d{3})", joined)
        if match:
            return match.group(1)
    return None


def list_ai_draft_features(
    base_url: str,
    auth_header: str,
    project_key: str,
) -> list[dict[str, Any]]:
    jql = (
        f'project = "{project_key}" '
        'AND issuetype = Feature '
        'AND labels = ai-draft '
        "ORDER BY key ASC"
    )
    payload = {
        "jql": jql,
        "fields": ["summary", "description", "labels", "status", "updated"],
        "maxResults": 100,
    }
    data = ac.request_json("POST", f"{base_url}/rest/api/3/search/jql", auth_header, payload)
    return data.get("issues", [])


def issue_comments(base_url: str, auth_header: str, issue_key: str) -> list[dict[str, Any]]:
    data = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}/comment?orderBy=created&maxResults=100",
        auth_header,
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


def classify(review_status: str) -> str:
    if review_status == "AI作業中":
        return "needsFix"
    if review_status == "Backlog Ready":
        return "backlogReady"
    if review_status in {"担当検討中", "SM・POチェック"}:
        return "inReview"
    return "aiDraft"


def available_transitions(
    base_url: str,
    auth_header: str,
    issue_key: str,
) -> list[dict[str, str | None]]:
    data = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}/transitions",
        auth_header,
    )
    return [
        {
            "id": transition.get("id"),
            "name": transition.get("name"),
            "to": transition.get("to", {}).get("name"),
        }
        for transition in data.get("transitions", [])
    ]


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    project_key = ac.env("JIRA_PROJECT_KEY", "SCRUM")
    result_file = Path(
        ac.env("AI_DRAFT_REVIEW_RESULT_FILE", "tmp/jira_ai_draft_review_status.json")
    )

    issues = list_ai_draft_features(base_url, auth, project_key)

    review_items: list[dict[str, Any]] = []
    counts: dict[str, int] = {
        "aiDraft": 0,
        "inReview": 0,
        "needsFix": 0,
        "backlogReady": 0,
    }

    for issue in issues:
        fields = issue.get("fields", {})
        summary = fields.get("summary", "")
        description = fields.get("description")
        jira_status = fields.get("status", {}).get("name")
        description_review_status = extract_review_status(description)
        review_status = ac.review_status_from_jira_status(jira_status)
        bucket = classify(review_status)
        counts[bucket] = counts.get(bucket, 0) + 1
        comments = issue_comments(base_url, auth, issue["key"])
        review_items.append(
            {
                "key": issue["key"],
                "featureId": extract_feature_id(summary, description),
                "summary": summary,
                "jiraStatus": jira_status,
                "pocReviewStatus": review_status,
                "jiraReviewStatus": review_status,
                "recommendedAction": ac.recommended_action_from_jira_status(jira_status),
                "descriptionReviewStatus": description_review_status,
                "classification": bucket,
                "updated": fields.get("updated"),
                "labels": fields.get("labels", []),
                "availableTransitions": available_transitions(base_url, auth, issue["key"]),
                "statusHistory": ac.issue_status_history(base_url, auth, issue["key"]),
                "commentCount": len(comments),
                "comments": comments,
                "url": f"{base_url}/browse/{issue['key']}",
            }
        )

    result = {
        "projectKey": project_key,
        "total": len(review_items),
        "counts": counts,
        "items": review_items,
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
