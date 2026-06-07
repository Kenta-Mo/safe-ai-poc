# 1. AI効率化POCターゲット整理

> 対象テーマ: PIプランニング準備からバックログ作成までの業務をAIで効率化する  
> 初期POCターゲット: USMからFeature / Story候補を作成し、PO / SMレビュー後にJiraへDraft登録する

---

## 1. POCの前提となる業務工程

このPOCは、SAFeのPI運営における以下の工程が存在する前提で検討する。

```mermaid
flowchart LR
    A[PIプラン準備] --> B[PIプランニング]
    B --> C[Iteration Plan]
    C --> D[Daily Scrum]
    D --> E[ART Sync]
    E --> F[Backlog Refinement]
    F --> G[System Demo]
    G --> H[Iteration Retrospective]
    H --> I[I&A]
```

各工程の主な作業は以下の通り。

| 区分 | 工程 | 主な作業 |
|---|---|---|
| PI単位 | PIプラン準備 | ビジョン更新、USM更新、Feature整理、Feature優先順位、Feature受入基準、Feature見積 |
| PI単位 | PIプランニング | ビジョン共有、feature説明、ストーリー分解、ストーリーのiteration配置、Draft Plan Review、PO Objective作成、Final Plan |
| Iteration単位 | Iteration Plan | ストーリー見積、タスク分解、担当決め、Goal設定 |
| 毎日 | Daily Scrum | Daily Stand up、ミートアフター、各自作業 |
| Iteration単位 | ART Sync | 依存・リスク・進捗確認 |
| Iteration単位 | Backlog Refinement | Story分解、見積、受入基準確認、優先順位確認 |
| Iteration単位 | System Demo | 完成物を見せる |
| Iteration単位 | Iteration Retrospective | 振り返り |
| PI単位 | I&A | PI System Demo、定量評価、Problem Solving Workshop、改善バックログ登録 |

---

## 2. POCで狙う業務課題

PIプランニングを質高く実施するためには、事前にビジョン、要求、優先順位、依存関係、バックログ候補を整理しておく必要がある。

特に「PIプラン準備」から「PIプランニング前半」では、以下のような作業が集中する。

- 業務要求やUSMの内容を読み解く
- USMをFeature候補へ整理する
- FeatureをStoryへ分解する
- Feature / Storyの受け入れ基準を記載する
- 優先度や見積に必要な情報を整理する
- PO / SMがレビューできる形に整える
- Jiraへ課題として登録する

これらは手作業が多く、作成者によって粒度や記載品質にばらつきが出やすい。  
POCでは、AIによるたたき台作成とJira連携により、バックログ作成の初期負荷を下げる。

---

## 3. POC対象工程

初期POCでは、全工程をAI化対象にしない。  
最初の対象は、後続のIteration PlanやBacklog Refinementの品質に影響する「バックログ準備」の領域に絞る。

| 対象 | 工程 | POCで扱う作業 | AIで効率化したいこと |
|---|---|---|---|
| 対象 | PIプラン準備 | USM更新 | USMの入力ルール、記入観点、抜け漏れを確認する |
| 対象 | PIプラン準備 | Feature整理 | Activity / Task / StoryをもとにFeature候補を作成する |
| 対象 | PIプラン準備 | Feature優先順位 | Business Value、MVP、PI方針をもとに優先度候補を提示する |
| 対象 | PIプラン準備 | Feature受入基準 | 受け入れ基準のたたき台を生成する |
| 対象 | PIプランニング | feature説明 | PO / SMレビュー用のFeature説明を作成する |
| 対象 | PIプランニング | ストーリー分解 | FeatureからStory候補を生成する |
| 対象 | PIプランニング | Draft Plan Review | PO / SMが確認できるレビュー一覧を作成する |
| 対象 | PIプランニング | Jira Draft登録 | Feature / Story / TaskをJira Draftとして登録する |

---

## 4. POC対象外工程

以下は重要な工程だが、初期POCでは対象外とする。  
ただし、初期POCの結果を踏まえて段階的に拡張する。

| 工程 | 対象外とする理由 | 将来の拡張候補 |
|---|---|---|
| Iteration Plan | 見積、担当決め、Goal設定はチーム判断が中心になるため | Story見積補助、タスク分解補助 |
| Daily Scrum | 日次運営であり、バックログ作成POCの主対象ではないため | 進捗要約、ブロッカー抽出 |
| ART Sync | チーム間依存やリスクの運営判断が中心になるため | 依存関係、リスク、進捗の要約 |
| Backlog Refinement | 初期POC後に扱うStory再分解や優先度調整の領域であるため | Story再分解、受入基準改善、重複確認 |
| System Demo | 完成物の確認イベントであり、バックログ生成より後工程のため | Demo結果のフィードバック整理 |
| Iteration Retrospective | 改善活動の抽出が主目的であり、初期POC範囲外のため | 改善候補抽出 |
| I&A | PI終了後の改善活動であり、初期POC範囲外のため | 改善バックログ登録 |

---

## 5. 初期POCで実現したい流れ

初期POCでは、USMを入力としてFeature / Story候補を作成し、PO / SMレビュー後にJiraへDraft登録する。

```mermaid
flowchart TB
    A[USM / Value Streamを入力] --> B[AI変換前レビュー]
    B --> C{入力修正が必要か}
    C -->|必要| D[入力修正<br/>業務担当者 / PO / SM]
    D --> A
    C -->|不要| E[Feature候補を作成]
    E --> F[Story候補へ分解]
    F --> G[受け入れ基準・実装観点・テスト観点を付与]
    G --> H[PO / SMレビュー]
    H --> I{Jira登録してよいか}
    I -->|差し戻し| E
    I -->|登録可| J[Jira Draft登録]
    J --> K[登録結果と根拠を記録]
```

---

## 6. 入力情報

POCでは、以下の情報を入力として扱う。

| 入力 | 内容 |
|---|---|
| Value Stream | PIプランニングの準備を整える、などの価値の流れ |
| Activity | 要求を整理する、USMを作成する、バックログ化する、などの活動 |
| Task | Activityを構成する具体作業 |
| Story | Role / Want / Reasonで表現された利用者価値 |
| PI方針 | 今回のPIで優先したいテーマや制約 |
| MVP | 最小限実現したい範囲 |
| 優先度判断材料 | Business Value、リスク、依存関係、期限 |
| Jiraプロジェクト情報 | Project Key、Issue Type、登録先 |

### 入力フォーマット例

```text
Value Stream:
  PIプランニングの準備を整える

Activity:
  要求を整理する

Task:
  USMを作成する

Story:
  業務担当者として、Activity / Task / Storyを記入したい。
  なぜなら、AIがFeature / Story / Taskへ変換できるようにしたいため。

Priority:
  High

MVP:
  PI1
```

---

## 7. AIが生成するもの

AIは入力情報をもとに、以下を生成する。

| 生成物 | 内容 |
|---|---|
| Feature候補 | 2週間以上3か月以内の粒度で、価値が分かるFeature名と説明を作成する |
| Story候補 | Feature配下に、見積可能なStory候補を作成する |
| Task候補 | 必要に応じてStoryを実装作業の単位へ分解する |
| ベネフィット仮説 | Featureがどのような価値を生むかを箇条書きで提示する |
| 受け入れ基準 | Feature / Storyの完了条件を確認可能な表現で提示する |
| 実装観点 | チームが見積・実装時に確認すべき観点を提示する |
| テスト観点 | 正常系、例外系、確認観点を提示する |
| Jira登録用JSON | Jira APIへ登録できる構造化データを作成する |

---

## 8. PO / SMレビュー

AIの出力はそのまま確定せず、PO / SMがレビューする。

レビュー観点は以下とする。

- PI方針に合っているか
- MVPとして過不足がないか
- Featureが2週間以上3か月以内の粒度になっているか
- Feature名から生み出す価値が分かるか
- Storyが見積可能な粒度になっているか
- 受け入れ基準が確認可能な表現になっているか
- チームが見積・実装できる情報になっているか
- Jiraに登録してよい状態か

---

## 9. Jira連携

PO / SMが確認した内容を、JiraへDraft相当で登録する。

```mermaid
flowchart LR
    A[レビュー済みAI生成結果] --> B[Jira登録用JSON]
    B --> C[Jira Feature Draft]
    B --> D[Jira Story Draft]
    B --> E[Jira Task Draft]
```

Jira登録時には、以下の項目を扱う。

| Jira項目 | 設定内容 |
|---|---|
| Issue Type | Feature / Story / Task |
| Summary | Feature名、Story名、Task名 |
| Description | 背景、目的、ベネフィット仮説、受け入れ基準、補足説明 |
| Acceptance Criteria | 受け入れ基準 |
| Priority | 優先度候補 |
| Parent / Link | FeatureとStory、StoryとTaskの関係 |
| Labels | `ai-poc`, `usm`, `backlog` |
| Status | DraftまたはBacklog |

### Jira登録直前チェック

Jira登録前には、機械的に確認できる項目をチェックする。

- Issue TypeがFeature / Story / Taskのいずれかになっているか
- Summaryが空でないか
- Descriptionに目的、ベネフィット仮説、受け入れ基準が含まれているか
- FeatureとStoryの親子関係を保持できるか
- 重複登録ではないか
- `DRY_RUN` でPayloadを確認済みか

---

## 10. POCスコープ

### In Scope

- USMまたはValue StreamからFeature候補を作成する
- FeatureからStory候補へ分解する
- Storyに受け入れ基準を追記する
- 実装方法やテスト観点を提案する
- PO / SMレビュー用の一覧を作成する
- JiraへDraft課題を登録する
- Jira登録結果と元入力のトレーサビリティを保持する

### Out of Scope

- ホワイトボード上の付箋・図形・線をAPIで直接配置する
- Jira上で課題を自動確定する
- AIだけで優先順位を最終決定する
- チームアサインを自動確定する
- 見積値を自動確定する
- Iteration Plan以降の運営自動化
- I&A後の改善バックログ自動登録

---

## 11. POCの成功条件

POCでは、以下を確認できれば成功とする。

- USMまたはValue StreamからFeature候補を生成できる
- Featureが2週間以上3か月以内の粒度になっている
- Feature名から生み出す価値が分かる
- Featureにベネフィット仮説と受け入れ基準が含まれている
- FeatureをStoryへ分解できる
- Storyに受け入れ基準、実装観点、テスト観点を付与できる
- PO / SMがレビューできる粒度で出力できる
- JiraへDraftとして登録できる
- 手作業での転記や初期たたき台作成の工数を削減できる

---

## 12. 最小アーキテクチャ

POCでは、Confluence、Jira、AI、連携スクリプトを以下の構成で扱う。

```mermaid
flowchart LR
    CF[Confluence / Markdown<br/>USM・Value Stream入力]
    SCRIPT[Python / Node.js<br/>変換スクリプト]
    AI[AI<br/>Feature・Story・Task生成]
    REVIEW[PO / SM<br/>レビュー]
    JIRA[Jira<br/>Draft登録]

    CF --> SCRIPT
    SCRIPT --> AI
    AI --> SCRIPT
    SCRIPT --> REVIEW
    REVIEW --> SCRIPT
    SCRIPT --> JIRA
```

| コンポーネント | 責務 |
|---|---|
| Confluence / Markdown | USM、Value Stream、PI方針、MVP、優先度判断材料を保持する |
| Python / Node.jsスクリプト | 入力取得、AI呼び出し、変換結果の整形、Jira登録、ログ出力を行う |
| AI | 入力チェック、Feature候補生成、Story分解、受け入れ基準・実装観点・テスト観点の提案を行う |
| PO / SM | AI出力を確認し、登録可否や修正方針を判断する |
| Jira | Feature / Story / TaskをDraft相当の課題として保持する |

### 起動方式

初期POCでは手動起動を基本とする。

- ローカルまたはGitHub Actionsからスクリプトを手動実行する
- 入力元はMarkdownまたはConfluenceページを指定する
- `DRY_RUN=true` でJira登録前のPayloadを確認する
- 問題なければ `DRY_RUN=false` でJiraへ登録する

運用化する場合は、ConfluenceのReady for AI状態をポーリングして自動実行する。

---

## 13. トレーサビリティ

AI生成物をJiraへ登録する場合、あとから根拠を追えるようにする。

Jira課題には以下を残す。

- 元になったUSMまたはValue Streamの参照
- AI変換日時
- 変換に使った入力ファイルまたはConfluenceページ
- PO / SMレビュー結果
- AIが提案したベネフィット仮説
- AIが提案した受け入れ基準、実装観点、テスト観点
- ラベル `ai-poc`, `usm`, `backlog`

---

## 14. 今後の拡張候補

初期POC後は、以下の領域へ拡張する。

- Confluence入力を起点にAI変換を開始する
- PO / SMからのQAや指摘コメントを取り込む
- Ready for AI状態をポーリングして変換処理を起動する
- Backlog RefinementでStoryを再分解する
- 優先度や依存関係を再提案する
- I&A後の改善バックログを登録する
- Confluenceページへレビュー結果を反映する
- ホワイトボードへの手動反映を支援するレイアウト案を生成する
