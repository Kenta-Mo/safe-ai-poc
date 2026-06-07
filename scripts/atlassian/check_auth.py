#!/usr/bin/env python3
"""
Check Atlassian Cloud authentication for Jira and Confluence.
"""

from __future__ import annotations

import sys

import common as ac


def main() -> int:
    ac.load_dotenv()
    base_url = ac.env("ATLASSIAN_BASE_URL", "https://1996kenta0510.atlassian.net").rstrip("/")
    auth = ac.atlassian_auth_header()

    jira_me = ac.request_json("GET", f"{base_url}/rest/api/3/myself", auth, timeout=30)
    confluence_spaces = ac.request_json(
        "GET",
        f"{base_url}/wiki/api/v2/spaces?limit=1",
        auth,
        timeout=30,
    )

    ac.print_json(
        {
            "baseUrl": base_url,
            "jira": {
                "ok": True,
                "accountId": jira_me.get("accountId"),
                "displayName": jira_me.get("displayName"),
                "emailAddress": jira_me.get("emailAddress"),
            },
            "confluence": {
                "ok": True,
                "spaceCountReturned": len(confluence_spaces.get("results", [])),
            },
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
