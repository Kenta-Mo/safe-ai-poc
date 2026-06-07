# 2. USM記入項目一覧

> 目的: PIプランニング準備からI&Aまでの業務を、USMとして記入するための項目を整理する  
> 使い方: 業務担当者、PO、SMが各工程を確認し、Role / Want / Reasonを埋めてStory化する

---

## USMに記載すべき基本項目

| 項目 | 説明 | 記入例 |
|---|---|---|
| 区分 | PI単位、Iteration単位、毎日など、作業が発生する時間軸 | PI単位 |
| 工程 | 業務やイベントのまとまり | PIプラン準備 |
| Activity | ユーザーが達成したい大きな活動 | PIプランニングの準備を整える |
| Task | Activityを実現するための具体的な作業 | Featureを整理する |
| Role | 誰として実施するか | PO、SM、業務担当者、チーム |
| Want | 何をしたいか、何ができるようになりたいか | Feature候補を確認したい |
| Reason | なぜ必要か、どんな価値があるか | PIプランニング前に計画可能なバックログを準備するため |
| Story | Role / Want / Reasonを文章化したもの | POとして、Feature候補を確認したい。なぜなら、PIプランニング前に計画可能なバックログを準備するため。 |
| 優先度 | Must / Should / Could、High / Medium / Lowなど | High |
| MVP / PI | どのPIやMVPで扱うか | PI1 |
| 受け入れ基準 | 完了したと判断できる条件 | Featureに目的、価値、優先度が記載されている |
| JiraレビューStatus | AI草案、PO確認中、要修正、PO確認済み、Backlog Readyなど | AI草案 |
| 補足観点 | 依存関係、リスク、制約、確認事項 | PO確認中に仕様観点の追加指摘あり |

---

## 工程別 USM記入項目一覧

| 区分 | 工程 | 主な作業 | 想定Role | Want | Reason | USM上のTask候補 |
|---|---|---|---|---|---|---|
| PI単位 | PIプラン準備 | ビジョン更新 | PO | PIで目指す方向性を更新したい | 関係者が同じ目的で計画できるようにするため | ビジョンを更新する |
| PI単位 | PIプラン準備 | USM更新 | 業務担当者 | 現状の業務要求をUSMに反映したい | FeatureやStoryの作成元を最新化するため | USMを更新する |
| PI単位 | PIプラン準備 | Feature整理 | PO | USMからFeature候補を整理したい | PIプランニングで扱えるバックログ候補を準備するため | Feature候補を整理する |
| PI単位 | PIプラン準備 | Feature優先順位 | PO | Featureの優先順位を決めたい | MVPやPI方針に合う順番で計画するため | Feature優先順位を設定する |
| PI単位 | PIプラン準備 | Feature受入基準 | PO | Featureの受け入れ基準を定義したい | 完了条件を関係者で確認できるようにするため | Feature受け入れ基準を作成する |
| PI単位 | PIプラン準備 | Feature見積 | チーム | Featureの規模感を見積もりたい | PI内で実現可能か判断するため | Featureを見積もる |
| PI単位 | PIプランニング | ビジョン共有 | PO | PIのビジョンをチームへ共有したい | チームが計画の目的を理解できるようにするため | ビジョンを共有する |
| PI単位 | PIプランニング | feature説明 | PO | Featureの目的と価値を説明したい | チームがStory分解や見積を行えるようにするため | Featureを説明する |
| PI単位 | PIプランニング | ストーリー分解 | チーム | FeatureをStoryへ分解したい | 実装と見積ができる単位にするため | Storyへ分解する |
| PI単位 | PIプランニング | ストーリーのiteration配置 | チーム | StoryをIterationへ配置したい | PI内の実行順序を計画するため | StoryをIterationへ配置する |
| PI単位 | PIプランニング | Draft Plan Review | PO / SM | Draft Planを確認したい | 計画の過不足やリスクを早期に見つけるため | Draft Planをレビューする |
| PI単位 | PIプランニング | AI草案登録 | AI / 連携スクリプト | AIが生成したFeature / Story / TaskをJiraへ登録したい | PO / SMがJira上で草案を確認できるようにするため | AI草案をJiraに登録する |
| PI単位 | PIプランニング | PO確認中への更新 | PO / SM | AI草案を確認対象にしたい | レビュー中の課題をJira上で明確にするため | Jira StatusをPO確認中に更新する |
| PI単位 | PIプランニング | AI草案レビュー | PO / SM | Jira上のAI草案をレビューしたい | Feature / Story / Taskの粒度、価値、受け入れ基準、仕様観点、テスト観点を確認するため | AI草案をレビューする |
| PI単位 | PIプランニング | 修正指摘 | PO / SM | AI草案に修正指摘を残したい | AIが指摘を取り込んで草案を改善できるようにするため | Jiraコメントで修正指摘を記録する |
| PI単位 | PIプランニング | 要修正への更新 | PO / SM | 修正が必要な草案を明確にしたい | AI再生成や人手修正の対象を判別するため | Jira Statusを要修正に更新する |
| PI単位 | PIプランニング | PO確認済みへの更新 | PO / SM | レビュー済みの草案を承認したい | Backlog Readyへ進めてよい課題を明確にするため | Jira StatusをPO確認済みに更新する |
| PI単位 | PIプランニング | Backlog Ready化 | PO / SM | チームが扱えるバックログとして確定したい | Refinementや見積に利用できる状態にするため | Jira StatusをBacklog Readyに更新する |
| PI単位 | PIプランニング | PO Objective作成 | PO | PO Objectiveを作成したい | PIで達成する成果を明確にするため | PO Objectiveを作成する |
| PI単位 | PIプランニング | Final Plan | PO / SM / チーム | Final Planを確定したい | PI開始前に実行可能な計画に合意するため | Final Planを確定する |
| Iteration単位 | Iteration Plan | ストーリー見積 | チーム | Storyを見積もりたい | Iteration内で実施可能な作業量を判断するため | Storyを見積もる |
| Iteration単位 | Iteration Plan | タスク分解 | チーム | StoryをTaskへ分解したい | 実装作業を担当できる粒度にするため | Taskへ分解する |
| Iteration単位 | Iteration Plan | 担当決め | チーム | Taskの担当を決めたい | 実行責任を明確にするため | 担当を決める |
| Iteration単位 | Iteration Plan | Goal設定 | チーム | Iteration Goalを設定したい | Iterationで達成する価値を明確にするため | Goalを設定する |
| 毎日 | Daily Scrum | Daily Stand up | チーム | 進捗と課題を共有したい | 当日の作業や支援が必要な点を明確にするため | 進捗を共有する |
| 毎日 | Daily Scrum | ミートアフター | チーム | 詳細な相談を別枠で行いたい | Daily Scrumを短く保ちながら課題を解消するため | ミートアフターを実施する |
| 毎日 | Daily Scrum | 機能追加時の影響調査 | チーム | 変更対象の影響範囲を確認したい | 既存機能への影響や追加対応の漏れを防ぐため | 影響範囲を調査する |
| 毎日 | Daily Scrum | 仕様書の作成 | チーム | 新規機能の仕様を文書化したい | 実装内容や確認観点を関係者で共有するため | 仕様書を作成する |
| 毎日 | Daily Scrum | 仕様書の更新 | チーム | 変更内容を仕様書へ反映したい | 実装後も仕様と成果物の整合性を保つため | 仕様書を更新する |
| 毎日 | Daily Scrum | 実装 | チーム | 担当Story / Taskを実装したい | Iteration Goal達成に向けて動く成果物を作るため | 機能を実装する |
| 毎日 | Daily Scrum | テスト観点の整理 | チーム | テストで確認すべき観点を整理したい | 受け入れ基準や仕様の確認漏れを防ぐため | テスト観点を整理する |
| 毎日 | Daily Scrum | テストケースの作成 | チーム | テストケースを作成したい | 実装結果を再現性のある形で確認するため | テストケースを作成する |
| 毎日 | Daily Scrum | テスト実施 | チーム | 作成したテストを実施したい | 実装が受け入れ基準を満たすか確認するため | テストを実施する |
| 毎日 | Daily Scrum | テスト結果の確認・修正 | チーム | テスト結果を確認し、不具合を修正したい | 品質を担保して完成物として提示できる状態にするため | テスト結果を確認し修正する |
| Iteration単位 | ART Sync | 依存・リスク・進捗確認 | SM / チーム | 依存関係、リスク、進捗を確認したい | チーム間のブロッカーを早期に解消するため | 依存・リスク・進捗を確認する |
| Iteration単位 | Backlog Refinement | Story分解 | PO / チーム | Storyをさらに分解したい | 見積や実装が難しいStoryを扱いやすくするため | Storyを再分解する |
| Iteration単位 | Backlog Refinement | 見積 | チーム | Storyを見積もりたい | 次Iteration以降の計画精度を高めるため | Storyを見積もる |
| Iteration単位 | Backlog Refinement | 受入基準確認 | PO / チーム | 受け入れ基準を確認したい | 完了条件の認識齟齬を減らすため | 受け入れ基準を確認する |
| Iteration単位 | Backlog Refinement | 優先順位確認 | PO | Storyの優先順位を確認したい | チームが価値の高い順に作業できるようにするため | 優先順位を確認する |
| Iteration単位 | System Demo | 完成物を見せる | チーム | 完成物を関係者へ見せたい | 実装した価値を確認し、フィードバックを得るため | 完成物をデモする |
| Iteration単位 | Iteration Retrospective | 振り返り | チーム / SM | Iterationを振り返りたい | 改善点を見つけ、次Iterationに反映するため | 振り返りを行う |
| PI単位 | I&A | PI System Demo | チーム | PI全体の成果を見せたい | PIで提供した価値を確認するため | PI System Demoを実施する |
| PI単位 | I&A | 定量評価 | PO / SM | PIの結果を定量的に評価したい | 目標達成度や改善余地を把握するため | 定量評価を行う |
| PI単位 | I&A | Problem Solving Workshop | PO / SM / チーム | 問題の原因と対策を整理したい | 次PIに向けて構造的な改善を行うため | Problem Solving Workshopを実施する |
| PI単位 | I&A | 改善バックログ登録 | PO / SM | 改善内容をバックログ化したい | 改善活動を継続的に追跡するため | 改善バックログを登録する |

---

## Story記入テンプレート

```text
<Role>として、
<Want>したい。
なぜなら、<Reason>のため。
```

### 記入例

```text
POとして、
USMからFeature候補を整理したい。
なぜなら、PIプランニングで扱えるバックログ候補を準備するため。
```

---

## AI変換に向けて追加であるとよい項目

| 項目 | 理由 |
|---|---|
| Business Value | FeatureやStoryの優先度候補をAIが判断しやすくするため |
| 依存関係 | StoryやFeatureの順序、リスクを整理するため |
| 制約条件 | 実装方法やテスト観点を提案しやすくするため |
| 関連Jira Issue | 既存バックログとの重複を確認するため |
| 関連Confluenceページ | 元情報へのトレーサビリティを確保するため |
| レビューコメント | PO / SMの判断や指摘をAIが取り込めるようにするため |
