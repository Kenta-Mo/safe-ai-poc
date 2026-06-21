#!/usr/bin/env python3
"""
Generate draft update proposals from structured review instructions.

This script does not update Jira. It prepares proposed changes for PO / SM
review and keeps approved=false by default.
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


def reusable_summary(similar: dict[str, Any]) -> list[str]:
    summaries = []
    for capability in similar.get("capabilities", []):
        if not capability.get("reusable"):
            continue
        files = capability.get("files", [])
        first_paths = [file.get("path") for file in files[:3]]
        summaries.append(
            f"{capability.get('capability')}: reuse {', '.join(path for path in first_paths if path)}"
        )
    return summaries


def proposal_for_instruction(
    instruction: dict[str, Any],
    reuse_notes: list[str],
) -> dict[str, Any]:
    kind = instruction.get("instructionType")
    issue_summary = instruction.get("issueSummary") or ""
    base = {
        "issueKey": instruction.get("issueKey"),
        "issueSummary": issue_summary,
        "sourceCommentId": instruction.get("sourceCommentId"),
        "instructionType": kind,
        "target": instruction.get("target"),
        "instruction": instruction.get("instruction"),
        "approved": False,
        "reuseNotes": reuse_notes,
    }

    if kind == "review_request_means":
        base.update(
            {
                "proposalType": "review_request_means",
                "proposedSummary": issue_summary,
                "proposedDescription": (
                    "Jira反映前にPO / SMがJiraコメント上で差分、変更理由、承認条件を確認できる"
                    "レビュー依頼を発行する。"
                ),
                "proposedAcceptanceCriteria": [
                    "Jiraコメント上で差分確認対象と変更理由を確認できる。",
                    "承認してJira反映する条件を確認できる。",
                    "未承認の更新案はJira本文へ反映されないことを確認できる。",
                ],
                "proposedSubtasks": [
                    {
                        "summary": "PO / SM向けレビュー依頼コメントを生成する",
                        "description": "差分JSONから変更対象、現在値、更新案、変更理由、承認条件をJiraコメントに整形する。",
                    },
                    {
                        "summary": "レビュー依頼コメントをJiraへ投稿する",
                        "description": "PO / SMがJira上で内容確認できるよう、対象Issueへレビュー依頼コメントを投稿する。",
                    },
                    {
                        "summary": "未承認更新案が反映されないことを確認する",
                        "description": "approved=falseの更新案はapply処理でスキップされることを確認する。",
                    },
                ],
                "changeReason": "PO / SMコメントで、Jira反映前の確認手段が必要と指摘されたため。",
            }
        )
    elif kind == "decomposition_workflow_rule":
        base.update(
            {
                "proposalType": "decomposition_workflow_rule",
                "proposedSummary": issue_summary,
                "proposedDescription": (
                    "実装前にFeature、Story、Taskへ分解し、進捗をTask単位で示す。"
                    " 分解結果や判断が必要な箇所では、PO / SM / 業務担当者へ確認を依頼する。"
                ),
                "proposedAcceptanceCriteria": [
                    "実装前にFeature、Story、Taskの分解結果を提示できる。",
                    "人に確認すべき論点と確認タイミングを示せる。",
                    "Task単位で進捗とテスト結果をJiraコメントへ残せる。",
                    "ローカルスキルとして再利用できる手順を保持できる。",
                ],
                "proposedSubtasks": [
                    {
                        "summary": "Featureとして提供価値と完了条件を整理する",
                        "description": "何の価値を出すか、対象工程、影響範囲、完了条件を整理する。",
                    },
                    {
                        "summary": "StoryとしてRole・求めるもの・理由・受け入れ基準へ分解する",
                        "description": "利用者視点で確認可能なStoryに分け、必要な確認者を明確にする。",
                    },
                    {
                        "summary": "Taskとして調査・設計・実装・テスト・レビュー依頼へ分解する",
                        "description": "実装前に作業単位、進捗表示、確認ゲート、テスト方針を決める。",
                    },
                ],
                "changeReason": "PO / SMコメントで、実装前の分解手順と人への確認ステップをルールまたはスキル化するよう求められたため。",
            }
        )
    elif kind in {"reuse_check_and_implementation", "implementation_clarification"}:
        base.update(
            {
                "proposalType": "implementation_plan",
                "proposedSummary": issue_summary,
                "proposedDescription": (
                    "実装前に既存処理を確認し、再利用可能な処理と追加実装が必要な処理を分ける。"
                    " 既存のprocess_ai_work_items.py、structure_review_instructions.py、common.pyを優先して再利用する。"
                ),
                "proposedAcceptanceCriteria": [
                    "既存処理で再利用できる箇所をJSONに出力できる。",
                    "不足している処理だけを追加実装対象として提案できる。",
                    "Jira本文は直接更新せず、更新案として保持できる。",
                ],
                "proposedSubtasks": [
                    {
                        "summary": "既存処理の類似機能を確認する",
                        "description": "common.py、process_ai_work_items.py、structure_review_instructions.pyを優先して再利用可否を確認する。",
                    },
                    {
                        "summary": "不足処理を追加実装する",
                        "description": "既存処理で足りない処理だけを追加し、既存API/ADF/UTF-8共通処理を再利用する。",
                    },
                    {
                        "summary": "更新案JSONと差分JSONを確認する",
                        "description": "PO / SMレビュー前にJira本文へ直接反映せず、approved=falseの提案として確認する。",
                    },
                ],
                "changeReason": "PO / SMコメントで、実装前の類似処理チェックと再利用性向上が求められたため。",
            }
        )
    elif kind == "subtask_registration":
        base.update(
            {
                "proposalType": "subtask_registration",
                "proposedSummary": issue_summary,
                "proposedDescription": (
                    "更新案JSONのproposedSubtasksを、親IssueのJira Subtaskとして登録する。"
                    " 題材はサブタスク分解処理そのものを検証しやすいSCRUM-29とする。"
                ),
                "proposedAcceptanceCriteria": [
                    "親Issueを選定できる。",
                    "proposedSubtasksからJira Subtaskを作成できる。",
                    "同じSummaryのSubtaskが既にある場合は重複登録しない。",
                ],
                "proposedSubtasks": [
                    {
                        "summary": "サブタスク候補からJira登録Payloadを作成する",
                        "description": "proposedSubtasksのsummaryとdescriptionをJira Subtaskの作成Payloadへ変換する。",
                    },
                    {
                        "summary": "既存Subtaskとの重複を確認する",
                        "description": "親Issueのsubtasksを取得し、同じSummaryのSubtaskは作成しない。",
                    },
                    {
                        "summary": "登録結果をJSONとJiraコメントに残す",
                        "description": "作成済み/スキップ済みのSubtaskをtmp配下のJSONとJiraコメントで確認できるようにする。",
                    },
                ],
                "changeReason": "PO / SMコメントで、サブタスク分解処理を実際にJira登録まで試すよう求められたため。",
            }
        )
    elif kind == "quality_rule_update":
        base.update(
            {
                "proposalType": "quality_rule_update",
                "proposedSummary": issue_summary,
                "proposedDescription": (
                    "コード変更時はテストコードの追加/更新とテスト実行を必須とし、"
                    "Jiraコメントへ確認結果を残す。"
                ),
                "proposedAcceptanceCriteria": [
                    "共通ルールとしてテスト必須方針を定義できる。",
                    "F-011ワークフローの自動テストでルールを検証できる。",
                    "対応コメントに実行したテスト結果を記録できる。",
                ],
                "proposedSubtasks": [],
                "changeReason": "PO / SMコメントで、テストコード実装とテスト実行を必須化するよう求められたため。",
            }
        )
    elif kind in {"rename_and_description_update", "rename", "description_update"}:
        base.update(
            {
                "proposalType": "content_update",
                "proposedSummary": issue_summary,
                "proposedDescription": instruction.get("recommendedUpdateHint"),
                "proposedAcceptanceCriteria": [
                    "変更対象、変更理由、参照コメントIDを確認できる。",
                    "PO / SMが承認するまでJira本文へ反映しない。",
                ],
                "proposedSubtasks": [],
                "changeReason": "PO / SMコメントで名称または説明の見直しが求められたため。",
            }
        )
    elif kind == "status_policy_update":
        base.update(
            {
                "proposalType": "status_policy_update",
                "proposedSummary": issue_summary,
                "proposedDescription": instruction.get("recommendedUpdateHint"),
                "proposedAcceptanceCriteria": [
                    "Jira実StatusとPOCレビューStatusの対応を確認できる。",
                    "recommendedActionの判定を確認できる。",
                ],
                "proposedSubtasks": [],
                "changeReason": "Status運用に関する指摘を反映するため。",
            }
        )
    else:
        base.update(
            {
                "proposalType": "general_update",
                "proposedSummary": issue_summary,
                "proposedDescription": instruction.get("recommendedUpdateHint"),
                "proposedAcceptanceCriteria": [
                    "指摘内容を更新案として確認できる。",
                    "PO / SMが承認するまでJira本文へ反映しない。",
                ],
                "proposedSubtasks": [],
                "changeReason": "PO / SMコメントを更新案として扱うため。",
            }
        )
    return base


def main() -> int:
    ac.load_dotenv()
    instructions_file = Path(
        ac.env("STRUCTURED_REVIEW_INSTRUCTIONS_FILE", "tmp/jira_structured_review_instructions.json")
    )
    similar_file = Path(ac.env("SIMILAR_CAPABILITIES_FILE", "tmp/similar_capabilities.json"))
    output_file = Path(ac.env("UPDATE_PROPOSALS_FILE", "tmp/jira_update_proposals.json"))

    instructions = load_json(instructions_file)
    similar = load_json(similar_file)
    reuse_notes = reusable_summary(similar)

    proposals = [
        proposal_for_instruction(instruction, reuse_notes)
        for instruction in instructions.get("instructions", [])
    ]
    result = {
        "instructionsFile": instructions_file.as_posix(),
        "similarCapabilitiesFile": similar_file.as_posix(),
        "total": len(proposals),
        "proposals": proposals,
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
