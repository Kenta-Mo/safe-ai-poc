from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).parent))

import common as ac
import generate_update_proposals as proposals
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


if __name__ == "__main__":
    unittest.main()
