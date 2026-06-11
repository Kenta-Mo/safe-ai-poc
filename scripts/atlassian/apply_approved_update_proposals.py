#!/usr/bin/env python3
"""
Apply approved Jira update proposals.

Only proposals with approved=true are applied. This prevents accidental updates
while PO / SM review is still pending.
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


def description_from_proposal(proposal: dict[str, Any]) -> dict[str, Any]:
    content = [
        ac.paragraph("AI更新案を承認済みとして反映しました。"),
        ac.paragraph(f"sourceCommentId: {proposal.get('sourceCommentId')}"),
        ac.paragraph(f"proposalType: {proposal.get('proposalType')}"),
        ac.paragraph(f"changeReason: {proposal.get('changeReason')}"),
        ac.heading("更新内容"),
        ac.paragraph(str(proposal.get("proposedDescription") or "")),
    ]
    criteria = proposal.get("proposedAcceptanceCriteria") or []
    if criteria:
        content.append(ac.heading("受け入れ基準"))
        content.append(ac.bullet_list([str(item) for item in criteria]))
    return ac.adf_doc(content)


def apply_proposal(base_url: str, auth: str, proposal: dict[str, Any]) -> dict[str, Any]:
    issue_key = proposal["issueKey"]
    fields: dict[str, Any] = {
        "description": description_from_proposal(proposal),
    }
    if proposal.get("proposedSummary"):
        fields["summary"] = str(proposal["proposedSummary"])[:255]

    ac.request_json(
        "PUT",
        f"{base_url}/rest/api/3/issue/{issue_key}",
        auth,
        {"fields": fields},
    )
    return {
        "issueKey": issue_key,
        "applied": True,
        "summary": fields.get("summary"),
        "sourceCommentId": proposal.get("sourceCommentId"),
        "url": f"{base_url}/browse/{issue_key}",
    }


def approval_error(proposal: dict[str, Any]) -> str | None:
    if proposal.get("approved") is not True:
        return "approved is not true"
    if not (proposal.get("approvedBy") or proposal.get("approvalCommentId")):
        return "approvedBy or approvalCommentId is required"
    return None


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    proposals_file = Path(ac.env("UPDATE_PROPOSALS_FILE", "tmp/jira_update_proposals.json"))
    output_file = Path(ac.env("APPLIED_UPDATE_PROPOSALS_FILE", "tmp/jira_applied_update_proposals.json"))

    proposals = load_json(proposals_file).get("proposals", [])
    approved = []
    skipped = []
    for proposal in proposals:
        error = approval_error(proposal)
        if error:
            skipped.append(
                {
                    "issueKey": proposal.get("issueKey"),
                    "sourceCommentId": proposal.get("sourceCommentId"),
                    "reason": error,
                }
            )
            continue
        approved.append(proposal)

    applied = [apply_proposal(base_url, auth, proposal) for proposal in approved]

    result = {
        "proposalsFile": proposals_file.as_posix(),
        "usageSpec": ac.APPROVAL_WORKFLOW_SPEC,
        "approvalPolicy": {
            "approved": True,
            "requiredAnyOf": ["approvedBy", "approvalCommentId"],
            "note": "PO / SM確認前の誤反映を防ぐため、approved=trueだけでなく承認メタ情報も必要です。",
        },
        "approvedCount": len(approved),
        "appliedCount": len(applied),
        "applied": applied,
        "skippedCount": len(skipped),
        "skipped": skipped,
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
