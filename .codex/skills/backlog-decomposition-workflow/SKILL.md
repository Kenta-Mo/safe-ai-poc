---
name: backlog-decomposition-workflow
description: Use when Codex is asked to implement or update backlog-related work, Jira automation, AI draft workflows, or any task that should be decomposed into Feature, Story, and Task before implementation. Triggers include requests to "分解", "フィーチャー/ストーリー/タスク", "実装前に整理", "人に確認", "PO/SM確認", or "進捗を示す".
---

# Backlog Decomposition Workflow

Use this skill to avoid jumping straight into implementation. Decompose the work, show progress, and ask for human confirmation at meaningful gates.

## Workflow

1. Define the Feature.
   - State the value, target process, scope, expected outcome, and completion condition.
   - Identify affected Jira/Confluence/docs/scripts.

2. Split into Stories.
   - Write each Story with Role, want, reason, and acceptance criteria.
   - Mark who should confirm it: PO, SM, business owner, or engineer.

3. Split into Tasks.
   - Include investigation, design, implementation, test, Jira/Confluence update, and review request tasks.
   - Keep tasks small enough to show progress and recover from review feedback.

4. Show progress before implementation.
   - Present the Feature, Stories, Tasks, open questions, and confirmation points.
   - If a decision affects scope, value, priority, or acceptance criteria, ask for human confirmation before editing production-facing artifacts.

5. Implement task by task.
   - Reuse existing scripts/helpers first.
   - Add or update tests for changed logic.
   - Run the relevant tests and syntax checks before posting completion comments.

6. Close the loop.
   - Comment on Jira with what changed, what was tested, created/updated issue keys, and remaining review points.
   - Move issues to `SM・POチェック` when human review is needed.

## Confirmation Gates

Ask or stop for human confirmation when:

- Feature value or scope is ambiguous.
- A Story changes acceptance criteria or priority.
- Generated Tasks will create/update Jira issues, Confluence pages, or external systems.
- The implementation would skip tests or cannot test an external dependency.
- Multiple reasonable decomposition paths exist and choosing one affects planning.

## Output Shape

For substantial work, start with:

```text
Feature:
- ...

Stories:
- ...

Tasks:
- ...

Confirmation:
- ...
```

Then proceed with implementation after the plan is clear or when the request already provides enough direction.
