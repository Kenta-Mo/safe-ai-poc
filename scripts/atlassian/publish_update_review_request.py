#!/usr/bin/env python3
"""
Publish a Jira comment that lets PO / SM review AI update proposals before apply.

Input:
- tmp/jira_update_diffs.json

Output:
- tmp/jira_review_request_packet.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import common as ac


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(ac.read_utf8(path))


def short_text(value: Any, limit: int = 500) -> str:
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False)
    else:
        text = str(value or "")
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def review_packet_from_diffs(diffs_data: dict[str, Any]) -> dict[str, Any]:
    items = []
    for diff in diffs_data.get("diffs", []):
        changes = []
        for change in diff.get("changes", []):
            changes.append(
                {
                    "field": change.get("field"),
                    "before": short_text(change.get("before")),
                    "after": short_text(change.get("after")),
                }
            )
        items.append(
            {
                "issueKey": diff.get("issueKey"),
                "issueSummary": diff.get("issueSummary"),
                "sourceCommentId": diff.get("sourceCommentId"),
                "proposalType": diff.get("proposalType"),
                "approved": diff.get("approved", False),
                "changeReason": diff.get("changeReason"),
                "currentJiraStatus": diff.get("currentJiraStatus"),
                "changes": changes,
            }
        )
    return {
        "reviewSpec": ac.REVIEW_REQUEST_SPEC,
        "approvalSpec": ac.APPROVAL_WORKFLOW_SPEC,
        "reviewGuide": diffs_data.get("reviewGuide") or ac.DIFF_REVIEW_GUIDE,
        "total": len(items),
        "items": items,
    }


def review_comment_text(packet: dict[str, Any]) -> str:
    lines = [
        "AI更新案レビュー依頼",
        "",
        "目的:",
        f"- {packet['reviewSpec']['purpose']}",
        "",
        "確認する人:",
        f"- {packet['reviewSpec']['whoReviews']}",
        "",
        "確認する場所:",
        f"- {packet['reviewSpec']['where']}",
        "",
        "承認してJira反映する条件:",
    ]
    lines.extend(f"- {item}" for item in packet["approvalSpec"]["approvalRequired"])
    lines.extend(
        [
            "",
            "注意:",
            "- approved=true だけでは反映しません。",
            "- approvedBy または approvalCommentId の証跡が必要です。",
            "- 未承認の更新案はJira本文へ反映されません。",
            "",
            "レビュー対象:",
        ]
    )
    if not packet.get("items"):
        lines.append("- 現在レビュー対象の差分はありません。")
    for item in packet.get("items", []):
        lines.extend(
            [
                f"- Issue: {item.get('issueKey')} {item.get('issueSummary')}",
                f"  - sourceCommentId: {item.get('sourceCommentId')}",
                f"  - proposalType: {item.get('proposalType')}",
                f"  - currentJiraStatus: {item.get('currentJiraStatus')}",
                f"  - changeReason: {item.get('changeReason')}",
                "  - changes:",
            ]
        )
        for change in item.get("changes", []):
            lines.extend(
                [
                    f"    - field: {change.get('field')}",
                    f"      before: {change.get('before')}",
                    f"      after: {change.get('after')}",
                ]
            )
    return "\n".join(lines)


def publish_comment(base_url: str, auth: str, issue_key: str, body_text: str) -> dict[str, Any]:
    result = ac.request_json(
        "POST",
        f"{base_url}/rest/api/3/issue/{issue_key}/comment",
        auth,
        {"body": ac.adf_doc_from_text(body_text)},
    )
    return {
        "issue": issue_key,
        "commentId": result.get("id"),
        "created": result.get("created"),
        "updated": result.get("updated"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue", required=True)
    parser.add_argument("--diff-file", default="tmp/jira_update_diffs.json")
    parser.add_argument("--output-file", default="tmp/jira_review_request_packet.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ac.configure_stdio()
    ac.load_dotenv()

    packet = review_packet_from_diffs(load_json(Path(args.diff_file)))
    body_text = review_comment_text(packet)
    result: dict[str, Any] = {
        "issue": args.issue,
        "diffFile": args.diff_file,
        "dryRun": args.dry_run,
        "packet": packet,
        "bodyText": body_text,
    }
    if not args.dry_run:
        base_url = ac.atlassian_base_url()
        auth = ac.atlassian_auth_header()
        result["publishedComment"] = publish_comment(base_url, auth, args.issue, body_text)

    ac.write_json(args.output_file, result)
    ac.print_json(result)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
