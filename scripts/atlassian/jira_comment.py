#!/usr/bin/env python3
"""
Create or update a Jira comment from a UTF-8 text file.

Required environment variables:
- ATLASSIAN_BASE_URL
- ATLASSIAN_EMAIL
- ATLASSIAN_API_TOKEN

Examples:
- python scripts/atlassian/jira_comment.py SCRUM-23 --body-file tmp/comment.txt
- python scripts/atlassian/jira_comment.py SCRUM-23 --comment-id 10001 --body-file tmp/comment.txt
"""

from __future__ import annotations

import argparse
import sys

import common as ac


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("issue_key")
    parser.add_argument("--comment-id")
    parser.add_argument("--body-file", required=True)
    args = parser.parse_args()

    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    body_text = ac.read_utf8(args.body_file)
    payload = {"body": ac.adf_doc_from_text(body_text)}

    if args.comment_id:
        method = "PUT"
        url = f"{base_url}/rest/api/3/issue/{args.issue_key}/comment/{args.comment_id}"
    else:
        method = "POST"
        url = f"{base_url}/rest/api/3/issue/{args.issue_key}/comment"

    result = ac.request_json(method, url, auth, payload)
    ac.print_json(
        {
            "issue": args.issue_key,
            "commentId": result.get("id"),
            "created": result.get("created"),
            "updated": result.get("updated"),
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
