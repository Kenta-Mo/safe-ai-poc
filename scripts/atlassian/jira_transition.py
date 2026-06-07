#!/usr/bin/env python3
"""Transition a Jira issue by target status name."""

from __future__ import annotations

import argparse
import sys

import common as ac


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("issue_key")
    parser.add_argument("--to", required=True, help="Target Jira status name")
    args = parser.parse_args()

    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    transitions = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{args.issue_key}/transitions",
        auth,
    ).get("transitions", [])
    transition = next(
        (
            item
            for item in transitions
            if item.get("to", {}).get("name") == args.to or item.get("name") == args.to
        ),
        None,
    )
    if not transition:
        available = [item.get("to", {}).get("name") for item in transitions]
        raise RuntimeError(f"Transition to {args.to} is unavailable. Available: {available}")

    ac.request_json(
        "POST",
        f"{base_url}/rest/api/3/issue/{args.issue_key}/transitions",
        auth,
        {"transition": {"id": transition["id"]}},
    )
    issue = ac.request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{args.issue_key}?fields=status,summary",
        auth,
    )
    ac.print_json(
        {
            "key": args.issue_key,
            "summary": issue.get("fields", {}).get("summary"),
            "status": issue.get("fields", {}).get("status", {}).get("name"),
        }
    )
    return 0


if __name__ == "__main__":
    ac.configure_stdio()
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
