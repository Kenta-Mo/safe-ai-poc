# 3. Feature一覧

> 対象: AI効率化POC  
> 前提: `2. USM記入項目一覧` に記載したPIプラン準備、PIプランニング、Iteration Plan、Daily Scrum、Backlog Refinement、System Demo、Retrospective、I&Aの作業をもとにFeatureを定義する  
> Feature粒度: 2週間以上、3か月以内で実現できる価値のまとまり

---

## Featureの考え方

Featureは、単なる機能や作業名ではなく、PO / SM / チームが受け取る価値単位で定義する。

このPOCでは、USMに記載された作業を以下の価値のまとまりへ整理する。

- PIプランニング前に計画可能なバックログを準備する
- Feature / Story / Taskを見積・実装可能な粒度へ整える
- 実装前に影響調査と仕様整理を行えるようにする
- 実装後に仕様書更新、テスト、修正まで進められるようにする
- Jira上で登録、レビュー、追跡できるようにする
- I&AやRetrospectiveの結果を改善バックログへつなげる

---

## Feature一覧

| ID | Feature | 対応するUSM工程 | 価値 | 想定期間 | 優先度 | 初期POC |
|---|---|---|---|---|---|---|
| F-001 | USMからPI計画に使えるFeature候補を作成できる | PIプラン準備 | PO / SMがPIプランニング前にFeature候補を確認できる | 2-4週 | High | Yes |
| F-002 | Featureから見積可能なStory / Task候補を作成できる | PIプランニング、Iteration Plan | チームが見積・実装に入れる粒度までバックログを分解できる | 2-4週 | High | Yes |
| F-003 | Storyに受け入れ基準と完了条件を付与できる | PIプラン準備、Backlog Refinement | PO / SMとチームが同じ完了条件でレビューできる | 2-3週 | High | Yes |
| F-004 | 機能追加時の影響調査観点を作成できる | Daily Scrum、Backlog Refinement | チームが既存機能への影響や追加対応漏れを早期に確認できる | 2-4週 | High | Yes |
| F-005 | Storyから仕様書の作成・更新観点を作成できる | Daily Scrum | 実装内容と仕様書の整合性を保ち、共有漏れを減らせる | 2-4週 | High | Yes |
| F-006 | Storyから実装方針と実装タスク候補を作成できる | Iteration Plan、Daily Scrum | チームが実装作業を開始しやすい粒度でTaskを確認できる | 2-4週 | High | Yes |
| F-007 | Storyからテスト観点とテストケース候補を作成できる | Daily Scrum、Backlog Refinement | 受け入れ基準に基づくテスト準備を早く始められる | 2-4週 | High | Yes |
| F-008 | テスト結果から修正Taskと確認観点を作成できる | Daily Scrum、System Demo | テスト結果やデモ結果をもとに修正作業を漏れなく整理できる | 3-6週 | Medium | No |
| F-009 | AI生成バックログをJiraへAI草案として登録できる | PIプラン準備、PIプランニング | AI生成結果をJira上でレビュー・追跡できる状態にする | 2-4週 | High | Yes |
| F-010 | Jira上のAI草案をPO / SMがレビューして承認・差し戻しできる | Draft Plan Review、Backlog Refinement | PO / SMがJira上でコメント、Status更新、承認判断を行える | 2-4週 | High | Yes |
| F-011 | PO / SMの指摘を取り込んでAI草案を改善できる | Draft Plan Review、Backlog Refinement | Jiraコメントを反映し、Feature / Story / Task候補を改善できる | 4-8週 | Medium | No |
| F-012 | AI変換からBacklog Readyまでの根拠を追跡できる | 全工程 | 元入力、AI生成結果、レビュー結果、Jira課題、Status遷移の関係を後から説明できる | 2-3週 | Medium | Yes |
| F-013 | Confluence入力を起点にAI変換を開始できる | USM更新、Ready for AI | Confluence上のUSMをそのままPOC入力として扱える | 3-6週 | Medium | No |
| F-014 | Retrospective / I&Aから改善バックログを作成できる | Iteration Retrospective、I&A | 振り返り結果を改善Feature / Storyとして蓄積できる | 4-8週 | Low | No |

---

## 初期POC対象Feature

初期POCでは、USMからJira Draft登録までの最小ループに加えて、実装・仕様書・テストへつながる観点生成まで扱う。

```mermaid
flowchart TB
    F001[F-001<br/>USMからFeature候補を作成]
    F002[F-002<br/>Story / Task候補を作成]
    F003[F-003<br/>受け入れ基準を付与]
    F004[F-004<br/>影響調査観点を作成]
    F005[F-005<br/>仕様書作成・更新観点を作成]
    F006[F-006<br/>実装方針・実装Taskを作成]
    F007[F-007<br/>テスト観点・テストケース候補を作成]
    F009[F-009<br/>JiraへAI草案登録]
    F010[F-010<br/>Jira上でPO / SMレビュー]
    F012[F-012<br/>根拠を追跡]

    F001 --> F002
    F002 --> F003
    F003 --> F004
    F003 --> F005
    F003 --> F006
    F003 --> F007
    F004 --> F009
    F005 --> F009
    F006 --> F009
    F007 --> F009
    F009 --> F010
    F010 --> F012
```

---

## Feature詳細

### F-001: USMからPI計画に使えるFeature候補を作成できる

**説明**  
USMのActivity / Task / Storyを読み取り、PIプランニングで扱えるFeature候補を作成する。

**ベネフィット仮説**
- PO / SMがFeature候補をゼロから作る時間を削減できる。
- USMの記載内容をFeature単位に整理し、PI計画の論点を早く見つけられる。
- Feature名と目的が揃うことで、関係者が同じ単位でバックログを議論できる。

**受け入れ基準**
- USMのActivity / Task / StoryからFeature候補が生成されている。
- Feature名から生み出す価値が分かる。
- 各Featureに目的、業務価値、優先度候補が記載されている。
- 生成元のUSM要素を追跡できる。

---

### F-002: Featureから見積可能なStory / Task候補を作成できる

**説明**  
Featureをユーザー価値、操作単位、実装作業単位へ分解し、チームが見積できるStory / Task候補を作成する。

**ベネフィット仮説**
- チームがBacklog Refinement前にStory候補を確認できる。
- StoryからTaskへの分解観点を標準化できる。
- 見積前に粒度の大きすぎるStoryや不足Taskを見つけられる。

**受け入れ基準**
- Feature配下に複数のStory候補が作成されている。
- StoryごとにRole、目的、期待価値が記載されている。
- Story配下に実装・調査・仕様・テストに関するTask候補が作成されている。
- Storyと親Feature、Taskと親Storyの関係が保持されている。

---

### F-003: Storyに受け入れ基準と完了条件を付与できる

**説明**  
Storyごとに完了条件、確認観点、必要に応じた例外条件を付与する。

**ベネフィット仮説**
- PO / SMがStoryの完了条件をレビューしやすくなる。
- チームが見積時に確認すべき論点を把握しやすくなる。
- 仕様書作成、実装、テストの基準になる情報を早い段階で用意できる。

**受け入れ基準**
- 各Storyに受け入れ基準が複数記載されている。
- 受け入れ基準が確認可能な表現になっている。
- 正常系だけでなく、必要に応じて例外系の確認観点が含まれている。
- 受け入れ基準が仕様観点、実装観点、テスト観点へ接続できる。

---

### F-004: 機能追加時の影響調査観点を作成できる

**説明**  
StoryやFeatureの内容をもとに、既存機能、画面、API、データ、運用、関連Jira課題への影響調査観点を作成する。

**ベネフィット仮説**
- 実装前に影響範囲を確認でき、追加対応漏れを減らせる。
- チームが調査対象を共通認識として持てる。
- Backlog Refinementや見積時の不確実性を減らせる。

**受け入れ基準**
- Storyごとに影響調査観点が生成されている。
- 既存機能、画面、API、データ、権限、運用の観点が必要に応じて含まれている。
- 調査結果を記録するTask候補が作成されている。
- 調査が必要な不明点がPO / SMレビュー用に明示されている。

---

### F-005: Storyから仕様書の作成・更新観点を作成できる

**説明**  
Story、受け入れ基準、影響調査観点をもとに、仕様書へ記載・更新すべき内容のたたき台を作成する。

**ベネフィット仮説**
- 新規機能の仕様書作成を始めやすくなる。
- 変更内容を仕様書へ反映する観点を早く洗い出せる。
- 実装後に仕様と成果物がずれるリスクを減らせる。

**受け入れ基準**
- Storyごとに仕様書へ記載すべき項目が生成されている。
- 既存仕様書を更新すべき観点が生成されている。
- 仕様書に残すべき業務ルール、画面項目、入力条件、出力条件が整理されている。
- 仕様書更新Task候補が作成されている。

---

### F-006: Storyから実装方針と実装タスク候補を作成できる

**説明**  
Story、受け入れ基準、仕様観点をもとに、チームが実装へ進むための実装方針とTask候補を作成する。

**ベネフィット仮説**
- チームが担当Taskを具体化しやすくなる。
- 実装前に必要な設計、調査、修正対象を整理できる。
- 見積や担当決めの精度を高められる。

**受け入れ基準**
- Storyごとに実装方針の候補が記載されている。
- 実装Task候補がJira登録可能な粒度で作成されている。
- 必要に応じて調査Task、設計Task、実装Task、レビューTaskに分かれている。
- 実装上のリスクや確認事項が明示されている。

---

### F-007: Storyからテスト観点とテストケース候補を作成できる

**説明**  
Story、受け入れ基準、仕様観点をもとに、テスト観点とテストケース候補を作成する。

**ベネフィット仮説**
- テスト観点を早い段階で整理できる。
- 受け入れ基準とテストケースの対応関係を確認できる。
- テスト漏れや例外系の見落としを減らせる。

**受け入れ基準**
- Storyごとにテスト観点が生成されている。
- 正常系、例外系、境界値、権限、データ条件の観点が必要に応じて含まれている。
- テストケース候補が作成されている。
- 受け入れ基準とテストケース候補の対応関係が確認できる。

---

### F-008: テスト結果から修正Taskと確認観点を作成できる

**説明**  
テスト結果やSystem Demoのフィードバックをもとに、修正Task、再確認観点、追加テスト観点を作成する。

**ベネフィット仮説**
- テスト結果の確認・修正作業をJira上で追跡しやすくなる。
- 不具合修正後に何を再確認すべきか明確になる。
- System Demo後の指摘を改善Taskへつなげやすくなる。

**受け入れ基準**
- テスト結果から修正Task候補が作成されている。
- 修正後の再確認観点が記載されている。
- 追加テストが必要な場合、テストケース候補が作成されている。
- 修正Taskと元Storyの関係が保持されている。

---

### F-009: AI生成バックログをJiraへAI草案として登録できる

**説明**  
AIが生成したFeature / Story / Task / 受け入れ基準 / 仕様観点 / テスト観点を、JiraへAI草案として登録する。

**ベネフィット仮説**
- AI生成結果をJira上でレビュー・追跡できる。
- Feature / Story / Taskの親子関係を早い段階で作れる。
- PO / SMが普段使うJira画面でAI草案を確認できる。

**受け入れ基準**
- AI生成Feature / Story / TaskがJiraに登録されている。
- 登録時のJira実Statusは `To Do` とし、POCレビューStatusとして `AI草案` と判定できる。
- Descriptionにベネフィット仮説、受け入れ基準、影響調査観点、仕様観点、実装観点、テスト観点が含まれている。
- Feature / Story / Taskの親子関係が保持されている。
- 元入力への参照とAI生成日時が記録されている。

---

### F-010: Jira上のAI草案をPO / SMがレビューして承認・差し戻しできる

**説明**  
Jiraに登録されたAI草案をPO / SMが確認し、コメント、Status更新、承認、差し戻しを行えるようにする。

**ベネフィット仮説**
- Jiraをレビューの正本にできる。
- PO / SMのコメントや判断履歴をJira上に残せる。
- Jira実StatusとPOCレビューStatusを分けて扱える。
- `To Do`、`担当検討中`、`AI作業中`、`SM・POチェック`、`完了` のJira実Statusをシステム連携で扱える。

**受け入れ基準**
- PO / SMがJira上でAI草案を確認できる。
- PO / SMがJiraコメントで修正指摘を残せる。
- PO / SMがJira実Statusを `SM・POチェック` や `完了` に更新できる。
- AIは `AI作業中` の課題だけを作業対象にし、`完了` の課題は追加対応不要として扱える。

**Story候補**

| Story ID | Story | Role | 目的 | 受け入れ基準 |
|---|---|---|---|---|
| S-010-001 | AI草案Featureのレビュー対象一覧を取得できる | PO / SM | Jira上で確認すべきAI草案を一覧で把握したい | `ai-draft` ラベル付きFeatureを取得できる。Issue Key、Summary、JiraレビューStatus、更新日時を一覧化できる。 |
| S-010-002 | AI草案FeatureのレビューStatusを読み取れる | PO / SM | Jira実Statusをもとにレビュー状態と次アクションを把握したい | Jiraで利用可能な実Statusを取得できる。実StatusをPOC用レビューStatusへマッピングできる。recommendedActionを出力できる。Description上のStatusは参考情報として保持できる。 |
| S-010-003 | JiraコメントからPO / SMの指摘を取得できる | PO / SM | Jira上に残したレビュー指摘をAIが読める形にしたい | 各Featureのコメントを取得できる。コメント投稿者、投稿日時、本文を出力できる。 |
| S-010-004 | PO / SMレビュー結果とStatus履歴を一覧JSONに出力できる | AI / 連携スクリプト | Jira上のStatus更新履歴を証跡として使い、レビュー結果を後から追跡したい | `tmp/jira_ai_draft_review_status.json` にIssue Key、レビューStatus、Status履歴、コメント、判定結果を出力できる。 |
| S-010-005 | PO / SM指摘があるAI草案を再作業対象として抽出できる | AI / 連携スクリプト | StatusとコメントからAIが対応すべき対象を明確にしたい | Jira実StatusがAI作業中のIssueを抽出できる。最新コメントを作業入力として保持できる。作業完了後に対象IssueをSM・POチェックへ戻せる。 |
| S-010-006 | 完了StatusのAI草案を追加対応不要として判別できる | PO / SM | 完了済みのバックログに対してAIが余計な再作業をしないようにしたい | Jira実Statusが完了のIssueをBacklog Readyとして判定できる。完了IssueのrecommendedActionをnoActionにできる。AI作業中のIssueだけを作業対象にできる。 |

---

### F-011: PO / SMの指摘を取り込んでAI草案を改善できる

**説明**  
JiraコメントやStatusをもとに、AIが修正指摘を取り込み、Feature / Story / Task候補を再生成または更新する。

**ベネフィット仮説**
- レビュー指摘をAIが再生成に活用できる。
- 指摘の反映漏れを減らせる。
- PO / SMとAIの協業ループをJira上で作れる。

**受け入れ基準**
- `AI作業中` のJira課題をAI再作業対象として検知できる。
- JiraコメントをAI入力として取り込める。
- コメントをもとにFeature / Story / Task候補を再生成できる。
- 再生成前後の差分を確認できる。

**Story候補**

| Story ID | Story | Role | 目的 | 受け入れ基準 |
|---|---|---|---|---|
| S-011-001 | JiraコメントをAI向け修正指示として構造化できる | AI / 連携スクリプト | PO / SMの自然文コメントを、更新案生成に使える入力データへ変換したい | AI作業中のIssueから最新のPO / SMコメントを取得できる。コメントをtarget、instructionType、instruction、sourceCommentId、recommendedUpdateHintに分解できる。対応コメントだけで作業指示がないIssueは構造化対象外にできる。構造化結果をJSONに出力できる。 |
| S-011-002 | 修正指示からFeature / Story / Taskの更新案を生成できる | AI | PO / SMの指摘を反映した改善案を、Jira反映前に確認できる形で作りたい | 実装前に既存スクリプトや共通処理の類似機能を確認できる。構造化された修正指示をもとにFeature、Story、Task候補、受け入れ基準の更新案を生成できる。元のJira本文は直接変更せず、approved=falseの更新案JSONとして保持できる。 |
| S-011-003 | 更新前後の差分を確認できる | PO / SM | AIがどこを直そうとしているか判断したい | 現在のJira本文と更新案の差分を出力できる。変更対象、変更理由、参照コメントを確認できる。 |
| S-011-004 | 承認された更新案をJiraへ反映できる | AI / 連携スクリプト | PO / SMが確認した更新案だけをJiraへ反映したい | approved=trueの更新案だけをJiraへ反映できる。反映後に対応コメントを投稿できる。対象IssueをSM・POチェックへ更新できる。 |

---

### F-012: AI変換からBacklog Readyまでの根拠を追跡できる

**説明**  
元入力、AI生成結果、PO / SMレビュー結果、Jira Status遷移、Backlog Ready判定を紐づけて記録する。

**ベネフィット仮説**
- Jira課題がどのUSM要素から作られたか説明できる。
- AI生成結果と人の判断を分けて確認できる。
- POC結果を評価するときに、変換品質や修正量を振り返れる。

**受け入れ基準**
- Jira課題から元入力ファイルまたはConfluenceページを参照できる。
- AI生成日時、Jira登録日時、レビュー日時、Backlog Ready化日時が記録されている。
- AI生成内容とPO / SM修正内容を区別できる。
- Feature / Story / TaskとIssue Keyの対応が残っている。
- Jira実StatusとPOCレビューStatusの対応関係を含めてStatus遷移が追跡できる。

| Story ID | Story | Role | 目的 | 受け入れ基準 |
|---|---|---|---|---|
| S-012-001 | USM元入力とJira Issueの対応を記録できる | AI / 連携スクリプト | Jira課題がどのUSM要素から作られたか説明したい | Jira Issueに元入力ファイルまたはConfluenceページ、USM Activity / Task / Story、生成元Feature IDを記録できる。 |
| S-012-002 | AI生成内容とPO / SM修正内容を区別して記録できる | PO / SM / AI | AI草案と人の判断を分けて確認したい | AI生成時点のSummary / Description / 受け入れ基準と、PO / SMレビュー後の変更内容を別項目として追跡できる。 |
| S-012-003 | Jira Status遷移とBacklog Ready判定を追跡できる | SM / AI | Backlog Readyになった根拠とタイミングを後から確認したい | Jira実Status、POCレビューStatus、Status遷移履歴、Backlog Ready判定日時、判定理由をJSONに出力できる。 |
| S-012-004 | Feature / Story / TaskとIssue Keyの対応を一覧化できる | PO / SM / エンジニア | 計画、レビュー、実装の単位を横断して追跡したい | Feature / Story / Task、親子関係、関連Issue Key、Subtask Key、元入力、レビューコメントIDを一覧JSONで確認できる。 |
| S-012-005 | 追跡結果をPOC評価用の証跡として出力できる | PO / SM / 業務担当者 | 変換品質や修正量を振り返り、POC評価に使いたい | 生成件数、修正件数、差し戻し件数、Backlog Ready化件数、未解決論点を集計して出力できる。 |

---

## 今後対象Feature

### F-013: Confluence入力を起点にAI変換を開始できる

**ベネフィット仮説**
- Confluence上のUSMをそのままPOC入力として扱える。
- Markdownへの転記を減らせる。
- PO / SMが普段使う場所からAI変換を始められる。

**受け入れ基準**
- ConfluenceページからUSMまたはValue Streamを取得できる。
- 取得した内容をAI変換用の入力形式へ正規化できる。
- 取得元ページのIDやURLを変換結果に残せる。

---

### F-014: Retrospective / I&Aから改善バックログを作成できる

**ベネフィット仮説**
- 振り返り結果を改善バックログとして蓄積できる。
- 改善活動をJira上で追跡できる。
- 次PIに向けた改善候補を早く整理できる。

**受け入れ基準**
- RetrospectiveまたはI&Aの入力から改善Feature候補を生成できる。
- 改善FeatureをStory / Task候補へ分解できる。
- Jiraへ改善バックログとして登録できる。
