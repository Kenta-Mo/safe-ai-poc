# USMからバックログ作成までの協業モデル

> 対象: 金融系コールセンター構築プロジェクト  
> 範囲: Confluence上のUSMを、AI支援によりJiraのSAFeバックログへ変換・レビュー・確定するプロセス

---

## 1. 目的

USMからJiraバックログを作成する作業において、人・Confluence・AI・Jiraの役割を明確にし、PI Planning前に品質の揃ったバックログを準備する。

このモデルでは、AIは「自動変換・草案生成・整合性チェック」を担い、最終判断はPO / SM / 業務担当者が行う。

---

## 2. 基本方針

| 方針 | 内容 |
|------|------|
| ConfluenceをUSMの正本とする | 業務部門が作成・更新するUSMはConfluenceで管理する |
| Jiraをバックログの正本とする | Epic / Feature / Story、見積、担当チーム、Sprint割当はJiraで管理する |
| AIは草案作成者とする | AIは変換・補完・整合性チェックを行うが、承認者にはしない |
| 人が承認ゲートを持つ | PO / SMがReady化し、PI Planningに持ち込める状態を判断する |
| 起動は段階的に自動化する | PI1は手動起動で始め、運用が固まったらReady for AIページのポーリング起動へ移行する |
| 変更履歴を残す | AI生成結果、修正指示、承認結果はJiraコメントまたはConfluence履歴に残す |

---

## 3. 登場者と役割

| 登場者 | 主な役割 | 責任範囲 |
|--------|----------|----------|
| 業務担当者 | USMの作成・業務妥当性レビュー | Activity / Task / Storyが実業務を表していること |
| PO | 優先度・ビジネス価値・MVPラインの判断 | PI対象、優先度、Ready判定 |
| SM | プロセス運営・レビュー促進 | レビュー期限、未解決事項、チーム調整 |
| RTE | ART全体の整合 | PI Planning前の準備状況、チーム間依存 |
| 開発チーム | 見積・実現性レビュー | Story Point、技術リスク、依存関係 |
| Confluence | USM・仕様情報の保管 | USM入力テンプレート、業務説明、変更履歴 |
| AI | 変換・補完・チェック | Epic / Feature / Story草案、SP推定、担当チーム推定 |
| Jira | バックログ管理 | Draft / Review / Ready / Committedの状態管理 |

---

## 4. 成果物の責任分担

| 成果物 | 正本 | 作成者 | レビュー者 | 承認者 |
|--------|------|--------|------------|--------|
| USM | Confluence | 業務担当者 | PO / SM | PO |
| Epic草案 | Jira | AI | PO / RTE | PO |
| Feature草案 | Jira | AI | PO / 開発チーム | PO |
| Story草案 | Jira | AI | PO / 開発チーム | PO |
| Story Point | Jira | AIが推定、開発チームが補正 | 開発チーム | PO |
| 担当チーム | Jira | AIが推定、SMが補正 | SM / RTE | PO / RTE |
| Sprint割当 | Jira | AIが提案、チームが調整 | 開発チーム / SM | PO |
| 受け入れ条件 | Jira | AIが生成 | PO / 開発チーム | PO |

---

## 5. 全体プロセス

```mermaid
flowchart LR
    A[業務担当者<br/>USM作成] --> B[Confluence<br/>USM保存]
    B --> C[PO/SM<br/>手動起動<br/>またはポーリング検出]
    C --> D[AI<br/>USM解析]
    D --> E[AI<br/>フィーチャー/ストーリー/タスク草案生成]
    E --> F[Jira<br/>Draft登録]
    F --> G[PO/SM<br/>レビュー]
    G -->|修正あり| H[AI<br/>再生成・更新]
    H --> F
    G -->|承認| I[Jira<br/>Ready化]
    I --> J[PI Planning<br/>チーム計画確定]
```

---

## 6. フェーズ別の協業モデル

| フェーズ | タイミング | 主担当 | 作業 | AIの役割 | 完了条件 |
|----------|------------|--------|------|----------|----------|
| 1. USM作成 | PI Planning -4週から-2週 | 業務担当者 | ConfluenceにActivity / Task / Storyを記入 | 入力形式チェック、抜け漏れ指摘 | USMが業務単位で保存されている |
| 2. AI変換 | -2週 | PO / SM + AI | 手動起動またはポーリング起動でUSMをフィーチャー / ストーリー / タスクに整理 | 草案生成、SP・優先度・担当チーム推定 | JiraにDraft登録されている |
| 3. PO/SMレビュー | -2週から-1週 | PO / SM | 優先度、MVPライン、粒度を確認 | 修正案提示、重複検知、受け入れ条件補完 | 指摘が解消されReady候補になる |
| 4. 開発レビュー | -1週 | 開発チーム | 見積、依存、実現性を確認 | 技術リスク候補の抽出 | SP・担当チーム・依存関係が妥当 |
| 5. Ready化 | -1週 | PO | PI Planningに持ち込む対象を確定 | Ready判定チェックリスト確認 | JiraステータスがReadyになる |
| 6. PI Planning | Day 0からDay 1 | PO / SM / 開発 | Sprint割当、チーム計画、リスク整理 | 過負荷・依存関係の可視化 | Committed Backlogになる |

---

## 6.1 フェーズ1詳細: USM作成

### 目的

業務担当者が、業務の流れ・ユーザーの目的・必要な操作をConfluence上に構造化して記入する。  
AIが後続で読み取れるように、表現の自由度を残しつつ、見出し・項目・粒度は標準化する。

### 入力単位

| 単位 | 内容 | 例 |
|------|------|----|
| 業務 | USMページの単位 | 個人営業、個人問い合わせ、法人営業、法人問い合わせ |
| Activity | ユーザーの大きな活動 | 架電準備、架電、商品提案、クロージング |
| Task | Activityを構成する作業 | 架電リストを確認する、顧客情報を事前確認する |
| Story | ユーザーが実現したいこと | 今日架電する個人顧客リストを確認したい |

### Confluence入力テンプレート

```markdown
# USM: 個人営業

## Activity: 架電準備

### Task: 架電リストを確認する
- Story ID: USM-CS-001
- Role: オペレーター
- Story: 今日架電する個人顧客リストを確認したい
- Priority: High
- Business Value: 架電漏れを防ぎ、当日の営業活動を開始できる
- Notes: 本日分、担当者別、キャンペーン別で確認したい

### Task: 顧客情報を事前確認する
- Story ID: USM-CS-002
- Role: オペレーター
- Story: 架電前に年齢・保有商品・利用履歴を確認したい
- Priority: High
- Business Value: 的外れな提案を避ける
- Notes: CIF連携有無はTBD
```

### 入力ルール

| ルール | 内容 | 理由 |
|--------|------|------|
| 1ページ1業務にする | 個人営業など業務単位でページを分ける | Jira変換時のEpic/Feature分類を安定させる |
| 見出しを固定する | `## Activity`、`### Task` を使う | AIとスクリプトが構造解析しやすい |
| Story IDを付ける | `USM-CS-001` 形式で採番する | ConfluenceとJiraのトレーサビリティを確保する |
| Roleを必須にする | オペレーター、SV、管理者など | User Story変換に必要 |
| Priorityを必須にする | High / Medium / Low | Sprint候補・MVP判断に使う |
| 業務価値を書く | なぜ必要かを1文で書く | Epic/Featureの仮説生成に使う |
| TBDを許容する | 未確定情報はTBDとして残す | 不明点を消さずレビュー論点にする |

### フェーズ1の作業手順

| Step | 担当 | 作業 | 出力 |
|------|------|------|------|
| 1-1 | SM | ConfluenceにUSMテンプレートを作成する | 業務別USMページ |
| 1-2 | 業務担当者 | Activity / Task / Storyを記入する | USMドラフト |
| 1-3 | 業務担当者 | Role / Priority / Business Valueを追記する | AI変換可能なUSM |
| 1-4 | AI | 入力形式をチェックする | 不備一覧 |
| 1-5 | 業務担当者 / PO | 不備・抜け漏れを修正する | USM完成版 |
| 1-6 | PO | AI変換対象として承認し、手動起動またはReady for AI設定を行う | 変換開始可能なUSM |

### AIによる入力チェック観点

| チェック観点 | 例 | AIの出力 |
|--------------|----|----------|
| 必須項目不足 | Roleがない、Priorityがない | 不備リスト |
| 粒度不一致 | Storyが大きすぎる、TaskとStoryが同じ | 分割・統合案 |
| 重複 | 同じ意味のStoryが複数ある | 重複候補 |
| 業務フローの抜け | 架電はあるが結果記録がない | 追加確認事項 |
| PI方針とのズレ | PI1対象外の24時間IVRが混入 | スコープ警告 |
| 表記ゆれ | オペ、オペレーター、担当者が混在 | 正規化案 |

### フェーズ1の完了条件

- 業務単位でConfluenceページが作成されている
- Activity / Task / Storyの階層が崩れていない
- Story ID、Role、Priority、Business Valueが入力されている
- 業務担当者が内容を確認済み
- POがAI変換に進めてよいと判断している
- TBDや論点がNotesとして残っている

---

## 6.2 フェーズ2詳細: AI変換

### 目的

ConfluenceのUSMを読み取り、Jiraに登録可能なSAFeバックログ草案へ変換する。  
この時点の成果物は確定バックログではなく、PO / SM / 開発チームがレビューするためのDraftとする。

### 変換ルール

| USM要素 | Jira要素 | 変換方針 |
|---------|----------|----------|
| 業務 | Jiraラベル / Component | 個人営業、法人営業などを識別する |
| Activity | Epic | 業務上の価値仮説を付ける |
| Task | Feature | 受け入れ条件を3項目程度生成する |
| Story | Story | As a / I want / So that形式に整形する |
| Priority | Priority / Sprint候補 | Highは前半Sprint候補、Mediumは中盤、Lowは後半または次PI |
| Role | Reporter補助情報 / Story本文 | User StoryのAs aに反映する |
| Notes / TBD | 説明欄 / リスク | 未確定事項として残す |

### AI変換の処理手順

| Step | 処理 | 内容 | 出力 |
|------|------|------|------|
| 2-1 | 起動 | PO / SMが手動起動、またはポーリングでReady for AIページを検出 | 対象pageId |
| 2-2 | Confluence取得 | 対象USMページ本文とメタ情報を取得 | USM原文 |
| 2-3 | 構造解析 | Activity / Task / Story / Role / Priorityを抽出 | 構造化USM |
| 2-4 | 正規化 | 表記ゆれ、ロール名、優先度を標準化 | 正規化済みUSM |
| 2-5 | バックログ整理 | フィーチャー / ストーリー / タスクへ整理・分解 | バックログ草案 |
| 2-6 | 補完生成 | 受け入れ基準、実装方法候補、テスト観点、リスクを生成 | 補完済み草案 |
| 2-7 | 推定付与 | SP候補、担当チーム、Sprint候補を付与 | 見積・割当候補 |
| 2-8 | 整合性チェック | 重複、親子関係、PI方針、依存を確認 | 警告・確認事項 |
| 2-9 | Jira Draft登録 | Jira APIでDraftステータス登録 | Jiraチケット |
| 2-10 | レビュー通知 | PO / SMにメンション通知 | レビュー依頼 |

### AIが生成するJira項目

| Jira項目 | 生成元 | 例 |
|----------|--------|----|
| Summary | Task / Story | 架電リストを確認する |
| Issue Type | 変換ルール | Epic / Feature / Story |
| Description | Story本文、業務価値、Notes | As a / I want / So that |
| Acceptance Criteria | AI補完 | 本日分リストが一覧表示される |
| Priority | USM Priority | High |
| Story Points候補 | AI推定 | 3 |
| PI | USMまたはPO方針 | PI1 |
| Sprint候補 | Priorityと依存関係から推定 | Sprint 1 |
| 担当チーム候補 | 業務・技術領域から推定 | SF-B |
| USM ID | Story ID | USM-CS-001 |
| Source URL | ConfluenceページURL | USMページへのリンク |
| Status | 固定 | Draft |

### 担当チーム推定ルール

| 条件 | 担当チーム候補 |
|------|----------------|
| 個人営業、個人問い合わせのSalesforce画面・ケース・商談 | SF-B |
| 法人営業、法人問い合わせのSalesforce画面・ケース・商談 | SF-A |
| CTI、IVR、着信ルーティング、通話録音、Amazon Connect | AWS |
| SalesforceとAWSの連携 | SFチーム + AWSの依存関係 |
| レポート、ダッシュボード | 主業務チーム。データ連携が必要な場合はAWS依存 |

### SP推定ルール

| SP候補 | 目安 |
|--------|------|
| 1 | 表示文言変更、選択肢追加など非常に小さい変更 |
| 2 | 単純な入力・参照・一覧表示 |
| 3 | 標準的な画面項目、ケース登録、CSV取込の基本機能 |
| 5 | CTI連携、外部連携、複数オブジェクト更新 |
| 8 | 複雑な業務ルール、複数チーム依存、非同期処理 |
| 13 | 不確実性が高く、分割検討が必要 |

### Jira Draft登録前の自動チェック

| チェック | Draft登録可否 |
|----------|---------------|
| Story IDがない | 登録しない |
| Roleがない | 警告付きで登録する |
| Priorityがない | Medium仮置きで登録する |
| Epic / Feature親子関係が不明 | 登録しない |
| SPが13以上相当 | 登録するが分割警告を付ける |
| PI1方針と明確に矛盾 | 登録するがスコープ警告を付ける |
| 重複候補あり | 登録するが重複候補リンクを付ける |

### AI変換結果の例

```json
{
  "issueType": "Story",
  "status": "Draft",
  "usmId": "USM-CS-001",
  "summary": "架電リストを確認する",
  "role": "オペレーター",
  "userStory": {
    "asA": "オペレーター",
    "iWant": "今日架電する個人顧客リストを確認したい",
    "soThat": "架電漏れを防ぎ、当日の営業活動を開始できる"
  },
  "acceptanceCriteria": [
    "本日分の架電リストが一覧表示される",
    "氏名、電話番号、前回架電日が表示される",
    "担当者別にリストを絞り込める"
  ],
  "priority": "High",
  "initialStoryPoints": 3,
  "teamCandidate": "SF-B",
  "sprintCandidate": "Sprint 1",
  "pi": "PI1",
  "parentFeature": "F1-1",
  "source": {
    "system": "Confluence",
    "usmPage": "USM: 個人営業"
  },
  "aiWarnings": []
}
```

### フェーズ2の完了条件

- Confluence USMからJira Draftが生成されている
- Epic / Feature / Storyの親子関係が設定されている
- USM IDでConfluenceとJiraを追跡できる
- SP、担当チーム、Sprint候補がInitial値として入っている
- AIの警告・確認事項がJiraコメントまたは説明欄に残っている
- PO / SMにレビュー依頼が通知されている

---

## 7. Jiraステータス案

| ステータス | 意味 | 遷移条件 |
|------------|------|----------|
| Draft | AIが生成した未レビューの草案 | Confluence USMから自動生成された |
| In Review | PO / SM / 開発が確認中 | POまたはSMがレビュー開始した |
| Rework | 修正が必要 | 粒度、優先度、受け入れ条件、依存に問題がある |
| Ready | PI Planningに持ち込める | POが承認し、最低限の見積・担当チームが入っている |
| Committed | PI Planningで確定 | チームが計画に組み込み、コミットした |

---

## 8. AIが担うべき処理

| 処理 | 内容 | 注意点 |
|------|------|--------|
| USM構造解析 | Activity / Task / Story / ロール / 優先度を抽出 | Confluenceテンプレートの見出しルールを前提にする |
| SAFe変換 | ActivityをEpic、TaskをFeature、StoryをUser Storyへ変換 | 機械的変換だけでなく業務価値を補足する |
| Story整形 | As a / I want / So that形式、受け入れ条件を生成 | 業務担当者の意図を変えない |
| 見積推定 | 1 / 2 / 3 / 5 / 8 / 13でSP候補を付与 | 最終決定は開発チーム |
| 担当チーム推定 | AWS / SF-A / SF-Bを推定 | CTI・音声・ルーティングはAWS、Salesforce画面・ケース管理はSFチーム |
| 重複検知 | 類似Story、重複Featureを指摘 | 統合判断はPO |
| 不整合検知 | PI方針、SP合計、Story数、担当チームの矛盾を指摘 | Jira登録前に警告する |

---

## 9. 承認ゲート

### Gate 1: USM完成確認

| チェック | 判定者 |
|----------|--------|
| Activity / Task / Storyが記載されている | SM |
| ロールが明記されている | SM |
| 優先度が付与されている | PO |
| 業務担当者レビューが完了している | 業務担当者 / PO |

### Gate 2: Jira Draft確認

| チェック | 判定者 |
|----------|--------|
| Epic / Feature / Storyの親子関係が妥当 | PO |
| Storyが1スプリントで完了できる粒度 | PO / 開発チーム |
| 受け入れ条件が検証可能 | PO / QA |
| 担当チームが妥当 | SM / RTE |
| 依存関係が明記されている | 開発チーム / RTE |

### Gate 3: Ready化

| チェック | 判定者 |
|----------|--------|
| PI対象として妥当 | PO |
| SPが暫定入力済み | 開発チーム |
| 優先度が明確 | PO |
| Sprint候補が設定済み | SM |
| 未解決の重大論点がない | PO / SM |

---

## 10. PI1での適用イメージ

PI1は個人営業の先行リリースを対象とする。

| 項目 | 内容 |
|------|------|
| 対象業務 | 個人営業 |
| PI1ゴール | 個人営業オペレーターが新システムで架電から申込受付まで完結できる |
| 既存バックログ | 3 Epics / 10 Features / 22 Stories |
| 主担当チーム | SF-B |
| 主な依存 | AWS Connect CTI連携、Salesforceケース・商談管理、CSVインポート |
| 重点レビュー観点 | 架電禁止ルール、個人情報保護、通話・申込記録の正確性 |

---

## 11. 運用上の論点

| 論点 | 現状 | 推奨対応 |
|------|------|----------|
| USMとJiraの正本管理 | USMはConfluence、バックログはJira想定 | 双方向同期ではなく、責務を分ける |
| AI生成物の責任 | AIが草案を生成 | PO承認前はDraft扱いにする |
| SPの扱い | AI推定と人の見積が混在しやすい | AI推定はInitial SP、開発見積はFinal SPとして分ける |
| Feature SPとStory SPの差 | 既存資料でFeature合計76SP、Story合計56SPの差がある | 集計ルールを明確化する |
| PI1ストーリー数 | 25件表記と22件表記が混在 | PI1対象は22 Storiesに統一するか、除外3件の扱いを明記する |
| 自動登録の範囲 | AIがJiraへ登録する案 | 初期はDraft登録まで、Ready化は人が行う |

---

## 12. 推奨する初期実装範囲

PI1では、完全自動化よりも「AI下書き + 人の承認」を重視する。

| 対象 | 方針 |
|------|------|
| Confluence入力 | テンプレートを固定し、AIが読みやすい形式にする |
| 起動方式 | まず手動起動。次にReady for AIページのポーリング検出へ移行する |
| AI変換 | Epic / Feature / Story / 受け入れ条件 / SP候補 / チーム候補を生成 |
| Jira登録 | Draftステータスで登録 |
| レビュー | PO / SMがJira上でコメント・修正指示 |
| 承認 | POがReady化 |
| PI Planning | Ready Backlogを使ってチームがCommittedへ移行 |

---

## 13. 次に整備するもの

- Confluence USMテンプレート
- Jiraカスタムフィールド定義
- Jiraステータス・ワークフロー定義
- AI変換プロンプト
- AI変換結果のJSONスキーマ
- DraftからReadyへ進めるレビュー観点チェックリスト

---

*作成: 2026-06-07*
