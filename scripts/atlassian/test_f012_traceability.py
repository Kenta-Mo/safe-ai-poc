from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).parent))

import export_f012_traceability as traceability


class F012TraceabilityTest(unittest.TestCase):
    def test_extract_traceability_from_description(self):
        description = "\n".join(
            [
                "Story ID: S-012-001",
                "Related Feature: SCRUM-19 / F-012",
                "Source: docs/3_feature_list.md",
                "USM Activity: PIプラン準備",
                "USM Task: Feature整理",
                "USM Story: POとしてFeature候補を確認したい",
            ]
        )

        result = traceability.extract_traceability_from_description(description)

        self.assertEqual(result["storyId"], "S-012-001")
        self.assertEqual(result["relatedFeature"], "SCRUM-19")
        self.assertEqual(result["source"], "docs/3_feature_list.md")
        self.assertEqual(result["usm"]["activity"], "PIプラン準備")
        self.assertEqual(result["usm"]["task"], "Feature整理")
        self.assertEqual(result["usm"]["story"], "POとしてFeature候補を確認したい")
        self.assertEqual(result["missingFields"], [])

    def test_missing_traceability_fields_are_reported(self):
        result = traceability.extract_traceability_from_description("Story ID: S-012-002")

        self.assertEqual(result["storyId"], "S-012-002")
        self.assertIn("source", result["missingFields"])
        self.assertIn("relatedFeature", result["missingFields"])
        self.assertIn("usmActivity", result["missingFields"])
        self.assertIn("usmTask", result["missingFields"])
        self.assertIn("usmStory", result["missingFields"])

    def test_milestone_at_returns_first_transition_time(self):
        history = [
            {"created": "2026-06-21T10:00:00.000+0900", "to": "AI作業中"},
            {"created": "2026-06-21T11:00:00.000+0900", "to": "AI作業中"},
        ]

        self.assertEqual(
            traceability.milestone_at(history, "AI作業中"),
            "2026-06-21T10:00:00.000+0900",
        )

    def test_latest_human_review_comment_skips_ai_response(self):
        comments = [
            {
                "id": "1",
                "author": "AI",
                "created": "2026-06-21T10:00:00.000+0900",
                "bodyText": "対応しました",
            },
            {
                "id": "2",
                "author": "PO",
                "created": "2026-06-21T10:10:00.000+0900",
                "bodyText": "受け入れ基準を追加して",
            },
        ]

        result = traceability.latest_human_review_comment(comments)

        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "2")


if __name__ == "__main__":
    unittest.main()
