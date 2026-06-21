from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


JIRA_STATUSES = {
    "To Do",
    "担当検討中",
    "AI作業中",
    "SM・POチェック",
    "完了",
}

REVIEW_STATUSES = {
    "AI草案",
    "担当検討中",
    "AI作業中",
    "SM・POチェック",
    "Backlog Ready",
}

JIRA_STATUS_TO_REVIEW_STATUS = {
    "To Do": "AI草案",
    "担当検討中": "担当検討中",
    "AI作業中": "AI作業中",
    "SM・POチェック": "SM・POチェック",
    "完了": "Backlog Ready",
}

QUALITY_RULES = [
    "コードを変更した場合は、対象ロジックのテストコードを追加または更新する。",
    "Jiraへ対応完了コメントを返す前に、関連テストと構文チェックを実行する。",
    "テストできない外部依存部分は、純粋ロジックを切り出してテストし、疎通確認結果をコメントに残す。",
]

DECOMPOSITION_RULES = [
    "実装前にFeature、Story、Taskの順で対象を分解する。",
    "Featureでは提供価値、対象工程、完了条件、影響範囲を明確にする。",
    "StoryではRole、求めるもの、理由、受け入れ基準を明確にする。",
    "Taskでは調査、設計、実装、テスト、Jira/Confluence反映、レビュー依頼に分ける。",
    "分解結果を提示してから、必要に応じてPO/SM/業務担当者へ確認を依頼する。",
    "確認待ちが必要な場合は、JiraをSM・POチェックまたは担当検討中へ戻す。",
    "実装中はTask単位で進捗を示し、完了時にテスト結果と残課題をJiraコメントへ残す。",
]

DIFF_REVIEW_GUIDE = {
    "where": "tmp/jira_update_diffs.json",
    "who": "PO / SM / 業務担当者 / エンジニア",
    "when": "AIが更新案を作った後、Jiraへ反映する前",
    "purpose": "AIがJiraの何をどう変更しようとしているかを人が判断するため",
    "checkFields": [
        "issueKey: 差分対象のJira Issue",
        "sourceCommentId: 差分の元になったレビューコメント",
        "proposalType: 更新案の種類",
        "changes[].field: 変更対象の項目",
        "changes[].before: 現在のJira内容",
        "changes[].after: AIが提案する変更後内容",
        "changeReason: 変更理由",
        "currentJiraStatus: 差分生成時点のJira Status",
        "subtaskCandidates: Jira登録前のSubtask候補",
    ],
}

APPROVAL_WORKFLOW_SPEC = {
    "feature": "承認されたAI更新案だけをJiraへ反映する",
    "whoApproves": "PO / SM",
    "whoRuns": "AI / 連携スクリプト",
    "when": "PO / SMが tmp/jira_update_diffs.json の差分を確認し、反映してよいと判断した後",
    "purpose": "AI草案を人の確認なしにJiraへ直接反映しないため",
    "approvalRequired": [
        "approved = true",
        "approvedBy または approvalCommentId が存在する",
        "issueKey が存在する",
    ],
    "notAppliedWhen": [
        "approved が true ではない",
        "承認者または承認コメントの証跡がない",
        "反映対象Issueが特定できない",
    ],
}

REVIEW_REQUEST_SPEC = {
    "feature": "AI更新案をJira反映前にPO / SMが確認できるようにする",
    "where": "Jiraコメント",
    "whoReviews": "PO / SM",
    "whoPublishes": "AI / 連携スクリプト",
    "when": "AIが更新案と差分JSONを生成した後、apply_approved_update_proposals.py を実行する前",
    "purpose": "PO / SMがJira上で差分、変更理由、承認方法を確認できるようにするため",
    "reviewCommentIncludes": [
        "差分確認対象のIssue",
        "参照元コメントID",
        "変更対象フィールド",
        "現在値",
        "更新案",
        "変更理由",
        "承認する場合の条件",
        "承認しない場合にJira本文へ反映されないこと",
    ],
}


def configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def load_dotenv(path: str = ".env") -> None:
    dotenv = Path(path)
    if not dotenv.exists():
        return
    for line in dotenv.read_text(encoding="utf-8-sig").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or value == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def basic_auth_header(email: str, token: str) -> str:
    raw = f"{email}:{token}".encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


def atlassian_auth_header() -> str:
    return basic_auth_header(env("ATLASSIAN_EMAIL"), env("ATLASSIAN_API_TOKEN"))


def atlassian_base_url() -> str:
    return env("ATLASSIAN_BASE_URL").rstrip("/")


def request_json(
    method: str,
    url: str,
    auth_header: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 45,
) -> dict[str, Any]:
    data = None
    headers = {
        "Accept": "application/json",
        "Authorization": auth_header,
    }
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            body = res.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed: {exc.code} {detail}") from exc


def read_utf8(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def print_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def text_node(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


def paragraph(text: str) -> dict[str, Any]:
    return {"type": "paragraph", "content": [text_node(text)]}


def heading(text: str, level: int = 3) -> dict[str, Any]:
    return {"type": "heading", "attrs": {"level": level}, "content": [text_node(text)]}


def bullet_list(items: list[str]) -> dict[str, Any]:
    return {
        "type": "bulletList",
        "content": [{"type": "listItem", "content": [paragraph(item)]} for item in items],
    }


def adf_doc(content: list[dict[str, Any]]) -> dict[str, Any]:
    return {"type": "doc", "version": 1, "content": content}


def adf_doc_from_text(text: str) -> dict[str, Any]:
    paragraphs = []
    for block in text.replace("\r\n", "\n").split("\n\n"):
        lines = [line for line in block.split("\n") if line.strip()]
        if lines:
            paragraphs.append(paragraph("\n".join(lines)))
    if not paragraphs:
        paragraphs.append(paragraph(""))
    return adf_doc(paragraphs)


def adf_text(node: Any) -> list[str]:
    texts: list[str] = []
    if isinstance(node, dict):
        if node.get("type") == "text" and node.get("text"):
            texts.append(str(node["text"]))
        for value in node.values():
            texts.extend(adf_text(value))
    elif isinstance(node, list):
        for item in node:
            texts.extend(adf_text(item))
    return texts


def review_status_from_jira_status(jira_status: str | None) -> str:
    if not jira_status:
        return "AI草案"
    return JIRA_STATUS_TO_REVIEW_STATUS.get(jira_status, "AI草案")


def recommended_action_from_jira_status(jira_status: str | None) -> str:
    if jira_status == "AI作業中":
        return "workRequired"
    if jira_status == "SM・POチェック":
        return "waitForReview"
    if jira_status == "完了":
        return "noAction"
    if jira_status == "担当検討中":
        return "waitForOwner"
    return "keepDraft"


def issue_status_history(base_url: str, auth_header: str, issue_key: str) -> list[dict[str, Any]]:
    data = request_json(
        "GET",
        f"{base_url}/rest/api/3/issue/{issue_key}/changelog?maxResults=100",
        auth_header,
    )
    history: list[dict[str, Any]] = []
    for entry in data.get("values", []):
        author = entry.get("author", {})
        for item in entry.get("items", []):
            if item.get("field") != "status":
                continue
            history.append(
                {
                    "created": entry.get("created"),
                    "author": author.get("displayName"),
                    "from": item.get("fromString"),
                    "to": item.get("toString"),
                }
            )
    return history
