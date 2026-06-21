from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).parent))

import common as ac
import apply_approved_update_proposals as apply_proposals
import generate_update_diffs as diffs
import generate_update_proposals as proposals
import publish_update_review_request as review_request
import register_proposed_subtasks as subtasks
import structure_review_instructions as instructions


class F011WorkflowTest(unittest.TestCase):
    def test_reuse_comment_is_structured_for_reuse_and_implementation(self):
        comment = "既存機能と類似しているので、再利用できる処理を確認して実装して"

        self.assertEqual(
            instructions.instruction_type(comment),
            "reuse_check_and_implementation",
        )
        self.assertEqual(
            instructions.target_field(comment),
            "reuse,implementation",
        )

    def test_response_comment_is_ignored(self):
        item = {
            "issueKey": "SCRUM-99",
            "latestUserComment": {
                "id": "10000",
                "bodyText": "対応しました。SM・POチェックをお願いします。",
            },
        }

        self.assertIsNone(instructions.structure_item(item))

    def test_update_proposal_includes_subtask_candidates(self):
        instruction = {
            "issueKey": "SCRUM-29",
            "issueSummary": "S-011-002 修正指示から更新案を生成できる",
            "sourceCommentId": "10070",
            "instructionType": "reuse_check_and_implementation",
            "target": "reuse,implementation",
            "instruction": "サブタスクとかAIで作れるようになってるの？",
        }

        proposal = proposals.proposal_for_instruction(
            instruction,
            ["process_ai_work_items.py: AI作業中の対象抽出を再利用可能"],
        )

        self.assertFalse(proposal["approved"])
        self.assertEqual(proposal["proposalType"], "implementation_plan")
        self.assertGreaterEqual(len(proposal["proposedSubtasks"]), 3)
        self.assertIn("既存処理", proposal["proposedSubtasks"][0]["summary"])

    def test_jira_status_maps_to_recommended_action(self):
        self.assertEqual(
            ac.recommended_action_from_jira_status("AI作業中"),
            "workRequired",
        )
        self.assertEqual(
            ac.recommended_action_from_jira_status("SM・POチェック"),
            "waitForReview",
        )
        self.assertEqual(
            ac.review_status_from_jira_status("完了"),
            "Backlog Ready",
        )

    def test_quality_rule_comment_is_structured(self):
        comment = "必ずテストコードを実装してテストするようにルールを追加して"

        self.assertEqual(instructions.instruction_type(comment), "quality_rule_update")
        self.assertEqual(instructions.target_field(comment), "qualityRule,implementation")
        self.assertTrue(any("テスト" in rule for rule in ac.QUALITY_RULES))

    def test_subtask_registration_comment_is_structured(self):
        comment = "サブタスク分解処理を使って実際にJiraに登録までしてみてほしい"

        self.assertEqual(instructions.instruction_type(comment), "subtask_registration")
        self.assertEqual(instructions.target_field(comment), "subtask,implementation")

    def test_decomposition_workflow_comment_is_structured(self):
        comment = (
            "フィーチャー、ストーリー、タスク と分解してから実装するように"
            "ルールかスキルを構築して"
        )

        self.assertEqual(
            instructions.instruction_type(comment),
            "decomposition_workflow_rule",
        )
        self.assertEqual(
            instructions.target_field(comment),
            "decompositionWorkflow,implementation",
        )
        self.assertTrue(any("Feature" in rule for rule in ac.DECOMPOSITION_RULES))

    def test_decomposition_workflow_proposal_includes_confirmation_tasks(self):
        instruction = {
            "issueKey": "SCRUM-29",
            "issueSummary": "S-011-002 修正指示から更新案を生成できる",
            "sourceCommentId": "10082",
            "instructionType": "decomposition_workflow_rule",
            "target": "decompositionWorkflow,implementation",
            "instruction": "フィーチャー、ストーリー、タスク と分解してから実装する",
        }

        proposal = proposals.proposal_for_instruction(instruction, [])

        self.assertEqual(proposal["proposalType"], "decomposition_workflow_rule")
        self.assertGreaterEqual(len(proposal["proposedSubtasks"]), 3)
        self.assertIn("Feature", proposal["proposedSubtasks"][0]["summary"])
        self.assertTrue(
            any("確認" in item for item in proposal["proposedAcceptanceCriteria"])
        )

    def test_subtask_payload_uses_parent_and_subtask_type(self):
        proposal = {"sourceCommentId": "10078", "proposalType": "subtask_registration"}
        subtask = {
            "summary": "登録結果をJSONとJiraコメントに残す",
            "description": "作成済み/スキップ済みのSubtaskを確認できるようにする。",
        }

        payload = subtasks.subtask_payload("SCRUM", "SCRUM-29", proposal, subtask)
        fields = payload["fields"]

        self.assertEqual(fields["parent"]["key"], "SCRUM-29")
        self.assertEqual(fields["issuetype"]["name"], "Subtask")
        self.assertEqual(fields["summary"], subtask["summary"])
        self.assertIn("ai-generated-subtask", fields["labels"])

    def test_diff_review_guide_explains_where_and_what_to_check(self):
        self.assertEqual(ac.DIFF_REVIEW_GUIDE["where"], "tmp/jira_update_diffs.json")
        self.assertTrue(any("changes[].before" in item for item in ac.DIFF_REVIEW_GUIDE["checkFields"]))
        self.assertTrue(any("changes[].after" in item for item in ac.DIFF_REVIEW_GUIDE["checkFields"]))

    def test_diff_output_includes_subtask_candidates(self):
        proposal = {
            "issueKey": "SCRUM-29",
            "issueSummary": "Sample",
            "sourceCommentId": "10082",
            "proposalType": "decomposition_workflow_rule",
            "proposedDescription": "after description",
            "proposedSubtasks": [{"summary": "Task", "description": "Do it"}],
        }
        snapshot = {
            "summary": "Sample",
            "descriptionText": "before description",
            "jiraStatus": "AI作業中",
        }

        diff = diffs.diff_for_proposal_with_snapshot(proposal, snapshot)

        self.assertEqual(diff["currentJiraStatus"], "AI作業中")
        self.assertTrue(any(change["field"] == "subtaskCandidates" for change in diff["changes"]))

    def test_approval_workflow_requires_human_evidence(self):
        self.assertIsNotNone(apply_proposals.approval_error({"approved": False}))
        self.assertEqual(
            apply_proposals.approval_error({"approved": True}),
            "approvedBy or approvalCommentId is required",
        )
        self.assertIsNone(
            apply_proposals.approval_error(
                {"approved": True, "approvalCommentId": "10084"}
            )
        )
        self.assertEqual(ac.APPROVAL_WORKFLOW_SPEC["whoApproves"], "PO / SM")

    def test_review_means_comment_is_structured(self):
        comment = "Jira反映前にPOやSMが内容を確認する手段はそもそもあるのか"

        self.assertEqual(instructions.instruction_type(comment), "review_request_means")
        self.assertEqual(instructions.target_field(comment), "reviewRequest,description")

    def test_review_request_packet_explains_jira_review_means(self):
        diffs_data = {
            "diffs": [
                {
                    "issueKey": "SCRUM-31",
                    "issueSummary": "承認された更新案をJiraへ反映できる",
                    "sourceCommentId": "10090",
                    "proposalType": "review_request_means",
                    "approved": False,
                    "changeReason": "PO / SM確認手段を明確にするため。",
                    "currentJiraStatus": "AI作業中",
                    "changes": [
                        {
                            "field": "description",
                            "before": "before",
                            "after": "after",
                        }
                    ],
                }
            ]
        }

        packet = review_request.review_packet_from_diffs(diffs_data)
        body = review_request.review_comment_text(packet)

        self.assertEqual(packet["reviewSpec"]["where"], "Jiraコメント")
        self.assertIn("AI更新案レビュー依頼", body)
        self.assertIn("approvedBy または approvalCommentId", body)
        self.assertIn("SCRUM-31", body)

    def test_review_request_proposal_includes_jira_comment_review_step(self):
        instruction = {
            "issueKey": "SCRUM-31",
            "issueSummary": "S-011-004 承認された更新案をJiraへ反映できる",
            "sourceCommentId": "10090",
            "instructionType": "review_request_means",
            "target": "reviewRequest,description",
            "instruction": "Jira反映前にPOやSMが内容を確認する手段はあるのか",
        }

        proposal = proposals.proposal_for_instruction(instruction, [])

        self.assertEqual(proposal["proposalType"], "review_request_means")
        self.assertTrue(any("Jiraコメント" in item for item in proposal["proposedAcceptanceCriteria"]))
        self.assertTrue(any("レビュー依頼コメント" in task["summary"] for task in proposal["proposedSubtasks"]))


if __name__ == "__main__":
    unittest.main()
