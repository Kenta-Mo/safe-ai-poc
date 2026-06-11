#!/usr/bin/env python3
"""
Generate human-readable diffs for proposed Jira updates.

Input:
- tmp/jira_update_proposals.json

Output:
- tmp/jira_update_diffs.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import common as ac


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(ac.read_utf8(path))


def diff_for_proposal(proposal: dict[str, Any]) -> dict[str, Any]:
    summary = proposal.get("issueSummary") or ""
    proposed_summary = proposal.get("proposedSummary") or summary
    proposed_description = proposal.get("proposedDescription") or ""
    proposed_criteria = proposal.get("proposedAcceptanceCriteria") or []

    changes = []
    if proposed_summary != summary:
        changes.append(
            {
                "field": "summary",
                "before": summary,
                "after": proposed_summary,
            }
        )
    changes.append(
        {
            "field": "description",
            "before": "Current Jira description is the source of truth in Jira.",
            "after": proposed_description,
        }
    )
    if proposed_criteria:
        changes.append(
            {
                "field": "acceptanceCriteria",
                "before": "Current acceptance criteria in Jira description.",
                "after": proposed_criteria,
            }
        )

    return {
        "issueKey": proposal.get("issueKey"),
        "issueSummary": summary,
        "sourceCommentId": proposal.get("sourceCommentId"),
        "proposalType": proposal.get("proposalType"),
        "approved": proposal.get("approved", False),
        "changeReason": proposal.get("changeReason"),
        "changes": changes,
        "reuseNotes": proposal.get("reuseNotes", []),
    }


def fetch_issue_snapshot(base_url: str, auth: str, issue_key: str) -> dict[str, Any]:
    issue = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}?fields=summary,description,status",
        auth,
    )
    fields = issue.get("fields", {})
    return {
        "summary": fields.get("summary"),
        "descriptionText": "\n".join(ac.adf_text(fields.get("description"))),
        "jiraStatus": fields.get("status", {}).get("name"),
    }


def diff_for_proposal_with_snapshot(
    proposal: dict[str, Any],
    snapshot: dict[str, Any],
) -> dict[str, Any]:
    diff = diff_for_proposal(proposal)
    proposed_summary = proposal.get("proposedSummary") or snapshot.get("summary")
    proposed_description = proposal.get("proposedDescription") or ""
    proposed_criteria = proposal.get("proposedAcceptanceCriteria") or []

    changes = []
    if proposed_summary != snapshot.get("summary"):
        changes.append(
            {
                "field": "summary",
                "before": snapshot.get("summary"),
                "after": proposed_summary,
            }
        )
    changes.append(
        {
            "field": "description",
            "before": snapshot.get("descriptionText"),
            "after": proposed_description,
        }
    )
    if proposed_criteria:
        changes.append(
            {
                "field": "acceptanceCriteria",
                "before": "See current Jira description.",
                "after": proposed_criteria,
            }
        )
    if proposal.get("proposedSubtasks"):
        changes.append(
            {
                "field": "subtaskCandidates",
                "before": [],
                "after": proposal.get("proposedSubtasks"),
            }
        )

    diff["currentJiraStatus"] = snapshot.get("jiraStatus")
    diff["changes"] = changes
    return diff


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    proposals_file = Path(ac.env("UPDATE_PROPOSALS_FILE", "tmp/jira_update_proposals.json"))
    output_file = Path(ac.env("UPDATE_DIFFS_FILE", "tmp/jira_update_diffs.json"))

    proposals = load_json(proposals_file)
    diffs = []
    for proposal in proposals.get("proposals", []):
        snapshot = fetch_issue_snapshot(base_url, auth, proposal["issueKey"])
        diffs.append(diff_for_proposal_with_snapshot(proposal, snapshot))
    result = {
        "proposalsFile": proposals_file.as_posix(),
        "reviewGuide": ac.DIFF_REVIEW_GUIDE,
        "total": len(diffs),
        "diffs": diffs,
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
