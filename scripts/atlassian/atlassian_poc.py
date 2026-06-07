#!/usr/bin/env python3
"""
Manual POC for Atlassian Cloud integration.

This reads Confluence content and creates a Jira draft-style issue. Japanese
text is built in Python and encoded by common.request_json, not passed through
PowerShell inline commands.
"""

from __future__ import annotations

import sys
import urllib.parse
from html.parser import HTMLParser
from typing import Any

import common as ac


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            self.parts.append(text)

    def text(self) -> str:
        return "\n".join(self.parts)


def extract_confluence_text(page: dict[str, Any]) -> str:
    body = page.get("body", {})
    storage = body.get("storage", {})
    html = storage.get("value") or page.get("body", {}).get("value") or ""
    parser = TextExtractor()
    parser.feed(html)
    return parser.text()


def jira_description(text: str) -> dict[str, Any]:
    paragraphs = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            paragraphs.append(ac.paragraph(stripped[:1000]))
    if not paragraphs:
        paragraphs.append(ac.paragraph("Generated from Confluence USM."))
    return ac.adf_doc(paragraphs[:20])


def main() -> int:
    ac.load_dotenv()
    base_url = ac.atlassian_base_url()
    auth = ac.atlassian_auth_header()
    page_id = ac.env("CONFLUENCE_PAGE_ID")
    project_key = ac.env("JIRA_PROJECT_KEY")
    issue_type = ac.env("JIRA_ISSUE_TYPE", "Task")
    dry_run = ac.env("DRY_RUN", "true").lower() != "false"

    query = urllib.parse.urlencode({"body-format": "storage"})
    confluence_url = f"{base_url}/wiki/api/v2/pages/{page_id}?{query}"
    page = ac.request_json("GET", confluence_url, auth, timeout=30)
    page_title = page.get("title", f"Confluence page {page_id}")
    page_text = extract_confluence_text(page)

    issue_payload = {
        "fields": {
            "project": {"key": project_key},
            "issuetype": {"name": issue_type},
            "summary": f"Draft from USM: {page_title}"[:255],
            "description": jira_description(
                "\n".join(
                    [
                        "AI連携POCでConfluenceから取得したUSMを元にしたDraftです。",
                        f"Source: {base_url}/wiki/spaces/~pages/{page_id}",
                        "",
                        page_text[:3000],
                    ]
                )
            ),
            "labels": ["ai-generated", "usm-draft"],
        }
    }

    if dry_run:
        print("DRY_RUN=true. Jira issue will not be created.")
        ac.print_json(issue_payload)
        return 0

    created = ac.request_json("POST", f"{base_url}/rest/api/3/issue", auth, issue_payload)
    ac.print_json(created)
    return 0


if __name__ == "__main__":
    ac.configure_stdio()
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
