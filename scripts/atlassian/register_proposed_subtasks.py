#!/usr/bin/env python3
"""
Register proposedSubtasks from update proposals as Jira Subtasks.

The script is intentionally conservative:
- reads proposedSubtasks from tmp/jira_update_proposals.json
- creates Subtask issues under the selected parent issue
- skips existing subtasks with the same summary
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import common as ac


SUBTASK_ISSUE_TYPE = "Subtask"


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(ac.read_utf8(path))


def proposals_for_parent(data: dict[str, Any], parent_key: str) -> list[dict[str, Any]]:
    return [
        proposal
        for proposal in data.get("proposals", [])
        if proposal.get("issueKey") == parent_key and proposal.get("proposedSubtasks")
    ]


def existing_subtask_summaries(base_url: str, auth: str, parent_key: str) -> set[str]:
    issue = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{parent_key}?fields=subtasks",
        auth,
    )
    summaries = set()
    for subtask in issue.get("fields", {}).get("subtasks", []):
        summary = subtask.get("fields", {}).get("summary")
        if summary:
            summaries.add(summary)
    return summaries


def subtask_description(parent_key: str, proposal: dict[str, Any], subtask: dict[str, Any]) -> dict[str, Any]:
    return ac.adf_doc(
        [
            ac.paragraph(f"Parent: {parent_key}"),
            ac.paragraph(f"Source proposal: {proposal.get('sourceCommentId')}"),
            ac.paragraph(f"Proposal type: {proposal.get('proposalType')}"),
            ac.paragraph(subtask.get("description", "")),
            ac.heading("Traceability", 3),
            ac.bullet_list(
                [
                    "Generated from proposedSubtasks.",
                    "Duplicate summaries are skipped.",
                    "Created by AI POC subtask registration script.",
                ]
            ),
        ]
    )


def subtask_payload(
    project_key: str,
    parent_key: str,
    proposal: dict[str, Any],
    subtask: dict[str, Any],
) -> dict[str, Any]:
    return {
        "fields": {
            "project": {"key": project_key},
            "parent": {"key": parent_key},
            "summary": subtask["summary"],
            "issuetype": {"name": SUBTASK_ISSUE_TYPE},
            "description": subtask_description(parent_key, proposal, subtask),
            "labels": ["ai-poc", "ai-generated-subtask", "f-011"],
        }
    }


def create_subtask(
    base_url: str,
    auth: str,
    project_key: str,
    parent_key: str,
    proposal: dict[str, Any],
    subtask: dict[str, Any],
) -> dict[str, Any]:
    payload = subtask_payload(project_key, parent_key, proposal, subtask)
    created = ac.request_json("POST", f"{base_url}/rest/api/3/issue", auth, payload)
    return {
        "key": created.get("key"),
        "summary": subtask.get("summary"),
        "url": f"{base_url}/browse/{created.get('key')}",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent", default="SCRUM-29")
    parser.add_argument("--project", default="SCRUM")
    parser.add_argument("--proposal-file", default="tmp/jira_update_proposals.json")
    parser.add_argument("--output-file", default="tmp/jira_registered_subtasks.json")
    args = parser.parse_args()

    ac.configure_stdio()
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()

    data = load_json(Path(args.proposal_file))
    proposals = proposals_for_parent(data, args.parent)
    existing = existing_subtask_summaries(base_url, auth, args.parent)

    created: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    for proposal in proposals:
        for subtask in proposal.get("proposedSubtasks", []):
            summary = subtask.get("summary")
            if not summary:
                skipped.append({"summary": summary, "reason": "missing summary"})
                continue
            if summary in existing:
                skipped.append({"summary": summary, "reason": "already exists"})
                continue
            result = create_subtask(base_url, auth, args.project, args.parent, proposal, subtask)
            created.append(result)
            existing.add(summary)

    result = {
        "parent": args.parent,
        "proposalFile": args.proposal_file,
        "createdCount": len(created),
        "created": created,
        "skippedCount": len(skipped),
        "skipped": skipped,
    }
    ac.write_json(args.output_file, result)
    ac.print_json(result)


if __name__ == "__main__":
    main()
