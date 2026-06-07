# USM-Jira-AI連携 詳細設計メモ

> 対象読者: エンジニア / アーキテクト  
> 対象範囲: ConfluenceのUSMをAIで解析・変換し、Jira Draftバックログとして登録・更新する連携基盤

---

## 1. 目的

PO / SM向けフローでは、システムを「Confluence・Jira・連携基盤」としてまとめている。  
本ドキュメントでは、その内側で発生するシステム処理とAI連携をエンジニア向けに詳細化する。

---

## 2. 全体アーキテクチャ

```mermaid
flowchart LR
    CF[Confluence<br/>USM正本]
    TRG[起動制御<br/>手動起動 / ポーリング]
    ORCH[変換オーケストレーター]
    STORE[ジョブ・変換結果ストア]
    AI[AI変換エンジン]
    VAL[検証処理]
    JR[Jira<br/>Draftバックログ正本]
    LOG[監査ログ / 実行ログ]

    CF --> TRG
    TRG --> ORCH
    ORCH --> CF
    ORCH --> AI
    AI --> ORCH
    ORCH --> VAL
    VAL --> ORCH
    ORCH --> JR
    ORCH --> STORE
    ORCH --> LOG
    AI --> LOG
```

---

## 3. コンポーネント責務

| コンポーネント | 役割 | 主な責務 |
|----------------|------|----------|
| Confluence | USMの正本 | USM本文、ページバージョン、作成者、更新者、Ready for AI状態を保持 |
| 起動制御 | 起動契機の管理 | PO / SMによる手動起動、またはReady for AIページの定期検出を行う |
| 変換オーケストレーター | 全体制御 | Confluence取得、AI呼び出し、Jira登録、再実行、通知、ログ出力 |
| AI変換エンジン | AI処理 | 変換前レビュー、USM構造抽出、Draft候補生成、質問・指摘の取り込み |
| 検証処理 | 機械的チェック | Jira必須フィールド、親子関係、既存Issue重複、件数突合 |
| Jira | バックログの正本 | フィーチャー / ストーリー / タスク Draft、レビューコメント、ステータス管理 |
| ジョブ・変換結果ストア | 中間結果保持 | ジョブ状態、AI入出力、警告、Confluence版、Jira Issue Key |
| 監査ログ / 実行ログ | 証跡 | 誰が、いつ、どの版を、どのAI結果で登録したか |

---

## 4. 処理シーケンス

### 4.1 Confluence更新からAI変換前レビュー

```mermaid
sequenceDiagram
    autonumber
    participant CF as Confluence
    participant ORCH as 変換オーケストレーター
    participant AI as AI変換エンジン
    participant STORE as ジョブストア
    participant PO as PO / SM

    ORCH->>CF: 手動指定またはポーリングで対象ページを検出<br/>pageId / version
    ORCH->>STORE: review job作成
    ORCH->>CF: ページ本文取得
    CF-->>ORCH: USM本文 / pageVersion / metadata
    ORCH->>AI: 変換前レビュー依頼<br/>USM本文 / 入力ルール / PI方針
    AI-->>ORCH: レビュー結果<br/>修正候補 / 不足項目 / 変換可否
    ORCH->>STORE: レビュー結果保存
    ORCH-->>PO: AIレビュー結果通知
```

### 4.2 Ready for AIからJira Draft登録

```mermaid
sequenceDiagram
    autonumber
    participant CF as Confluence
    participant ORCH as 変換オーケストレーター
    participant AI as AI変換エンジン
    participant VAL as 検証処理
    participant JR as Jira
    participant STORE as ジョブストア

    ORCH->>CF: Ready for AIページを取得<br/>手動指定 / 定期ポーリング
    CF-->>ORCH: pageId / version / approvedBy
    ORCH->>STORE: conversion job作成
    ORCH->>CF: ページ本文取得
    CF-->>ORCH: USM本文 / pageVersion / metadata

    ORCH->>AI: USM構造抽出依頼
    AI-->>ORCH: 正規化済みUSM<br/>Activity / Task / Story

    ORCH->>AI: Draft候補生成依頼<br/>正規化済みUSM / 変換ルール
    AI-->>ORCH: Draft候補JSON

    ORCH->>VAL: Jira登録直前チェック
    VAL-->>ORCH: 登録可能JSON / 警告一覧

    ORCH->>JR: フィーチャーDraft登録
    JR-->>ORCH: Feature Issue Keys
    ORCH->>JR: ストーリーDraft登録
    JR-->>ORCH: Story Issue Keys
    ORCH->>JR: タスクDraft登録
    JR-->>ORCH: Task Issue Keys
    ORCH->>JR: AI変換サマリーコメント登録
    ORCH->>STORE: Jira Issue Keyと変換結果を保存
```

### 4.3 JiraコメントからAI修正取り込み

```mermaid
sequenceDiagram
    autonumber
    participant JR as Jira
    participant ORCH as 変換オーケストレーター
    participant AI as AI変換エンジン
    participant STORE as ジョブストア
    participant PO as PO / SM

    ORCH->>JR: In Review中のコメントを取得<br/>手動指定 / 定期ポーリング
    JR-->>ORCH: issueKey / commentId / author
    ORCH->>JR: コメント本文と対象Draft取得
    JR-->>ORCH: コメント本文 / Issue本文 / 関連Issue
    ORCH->>AI: 指摘取り込み依頼<br/>コメント / Draft / 変換履歴
    AI-->>ORCH: 修正案 / 回答案 / 更新対象
    ORCH->>JR: Draft更新
    ORCH->>JR: 回答案コメント追記
    ORCH->>STORE: 指摘取り込み履歴保存
    ORCH-->>PO: 更新完了通知
```

---

## 5. データモデル

### 5.1 変換ジョブ

```json
{
  "jobId": "conv-20260607-0001",
  "jobType": "pre_review | conversion | comment_revision",
  "status": "queued | running | succeeded | failed | cancelled",
  "source": {
    "system": "confluence",
    "pageId": "123456",
    "pageVersion": 12,
    "pageTitle": "USM: 個人営業",
    "updatedBy": "business-user",
    "approvedBy": "po-user"
  },
  "timestamps": {
    "createdAt": "2026-06-07T10:00:00+09:00",
    "startedAt": "2026-06-07T10:00:05+09:00",
    "finishedAt": "2026-06-07T10:02:10+09:00"
  }
}
```

### 5.2 正規化済みUSM

```json
{
  "businessArea": "個人営業",
  "pi": "PI1",
  "activities": [
    {
      "activityId": "ACT-CS-001",
      "title": "架電準備",
      "tasks": [
        {
          "taskId": "TASK-CS-001",
          "title": "架電リストを確認する",
          "stories": [
            {
              "usmId": "USM-CS-001",
              "role": "オペレーター",
              "priority": "High",
              "text": "今日架電する個人顧客リストを確認したい",
              "businessValue": "架電漏れを防ぐ",
              "notes": []
            }
          ]
        }
      ]
    }
  ]
}
```

### 5.3 Jira Draft候補

```json
{
  "features": [
    {
      "externalId": "F-CS-001",
      "summary": "架電リスト・顧客情報参照",
      "description": "個人営業オペレーターが架電前に必要な情報を確認できる。",
      "acceptanceCriteria": [
        "本日分の架電リストが一覧表示される",
        "顧客詳細情報を参照できる"
      ],
      "sourceActivity": "架電準備",
      "teamCandidate": "SF-B",
      "pi": "PI1",
      "status": "Draft"
    }
  ],
  "stories": [
    {
      "externalId": "USM-CS-001",
      "summary": "架電リストを確認する",
      "description": "オペレーターとして、今日架電する個人顧客リストを確認したい。なぜなら、架電漏れを防ぐため。",
      "acceptanceCriteria": [
        "本日分リストが一覧表示される",
        "氏名、電話番号、前回架電日が表示される"
      ],
      "initialStoryPoints": 3,
      "parentFeatureExternalId": "F-CS-001",
      "teamCandidate": "SF-B",
      "status": "Draft"
    }
  ],
  "tasks": [
    {
      "summary": "Salesforceリストビューを作成する",
      "description": "個人営業向けの本日架電リストビューを作成する。",
      "parentStoryExternalId": "USM-CS-001",
      "testViewpoint": "担当者別・日付別に表示対象が変わることを確認する"
    }
  ]
}
```

---

## 6. API連携

### 6.1 Confluence取得

| 用途 | 入力 | 出力 |
|------|------|------|
| ページ本文取得 | pageId、version | storage形式またはMarkdown化された本文 |
| メタ情報取得 | pageId | title、version、updatedBy、updatedAt、labels |
| Ready for AI判定 | pageId | label、page property、ステータス値 |

### 6.2 Jira登録・更新

| 用途 | 入力 | 出力 |
|------|------|------|
| Feature Draft作成 | project、summary、description、PI、teamCandidate | issueKey |
| Story Draft作成 | parentFeature、USM ID、summary、description、SP候補 | issueKey |
| Task Draft作成 | parentStory、summary、description、testViewpoint | issueKey |
| コメント登録 | issueKey、commentBody、mention | commentId |
| Draft更新 | issueKey、field updates | updated issue |

### 6.3 AI呼び出し

| 処理 | 入力 | 出力 |
|------|------|------|
| 変換前レビュー | USM本文、入力ルール、PI方針 | 修正候補、不足項目、変換可否 |
| USM構造抽出 | USM本文 | 正規化済みUSM |
| Draft候補生成 | 正規化済みUSM、変換ルール | Jira Draft候補JSON |
| 指摘取り込み | Jiraコメント、対象Draft、変換履歴 | 修正案、回答案 |

---

## 7. ConfluenceからPython/Node.jsスクリプトを動かす仕組み

Confluence自体が直接Python/Node.jsを実行するわけではない。  
本プロジェクトでは、まずPO / SMが対象ページを指定してPython/Node.jsスクリプトを手動起動する。  
運用が固まったら、スクリプトが定期的にConfluenceを確認し、`Ready for AI` のページだけを検出して処理するポーリング起動へ移行する。

---

### 7.1 基本構成

```mermaid
flowchart LR
    CF[Confluence<br/>USMページ]
    EVT[起動制御<br/>手動起動 / ポーリング]
    RUN[実行環境<br/>GitHub Actions / バッチサーバ]
    SCRIPT[Python / Node.js<br/>変換スクリプト]
    AI[AI API]
    JR[Jira API]

    CF --> EVT
    EVT --> RUN
    RUN --> SCRIPT
    SCRIPT --> CF
    SCRIPT --> AI
    SCRIPT --> JR
```

処理の流れ:

1. 業務担当者がConfluenceのUSMページを保存する
2. PO / SMがAI変換してよいページを確認する
3. PO / SMが手動でスクリプトを起動する、またはスクリプトが定期実行で `Ready for AI` ページを検出する
4. スクリプトがConfluence APIでページ本文を取得する
5. スクリプトがAI APIを呼び出し、レビューまたは変換を依頼する
6. スクリプトがJira APIでDraft登録・コメント登録を行う

---

### 7.2 起動方式の選択肢

| 方式 | 概要 | メリット | 注意点 |
|------|------|----------|--------|
| 手動起動 | PO / SMがGitHub Actionsやローカル/社内バッチを手動実行する | POCで扱いやすく、意図しない変換を防げる | 運用負荷が残る |
| ポーリング起動 | スクリプトが定期的にConfluence APIを見に行き、Ready for AIページだけ処理する | 構成が単純 | リアルタイム性は低い |
| Jira/Confluence Automation経由 | Automationから外部APIやバッチ起動を補助する | Atlassian設定で制御しやすい | Automationの制約を受ける |

本プロジェクトの推奨は **手動起動 → ポーリング起動**。  

---

### 7.3 手動起動パターン

```mermaid
sequenceDiagram
    autonumber
    participant PO as PO / SM
    participant RUN as 実行環境
    participant PY as Python/Node.jsスクリプト
    participant CF as Confluence
    participant AI as AI API
    participant JR as Jira API

    PO->>RUN: 対象pageIdを指定して手動実行
    RUN->>PY: スクリプト実行
    PY->>CF: ページ本文取得
    CF-->>PY: USM本文
    PY->>AI: 変換前レビュー / Draft候補生成
    AI-->>PY: AI結果
    PY->>JR: Draft登録 / コメント登録
    JR-->>PY: issueKey / commentId
```

実装候補:

| 実行環境 | 例 |
|----------|----|
| GitHub Actions | `workflow_dispatch` でpageIdを指定して実行 |
| 社内バッチ | コマンドライン引数でpageIdを指定して実行 |
| ローカル実行 | POC時に開発者端末からスクリプト実行 |

---

### 7.4 GitHub Actionsで手動起動する例

GitHub Actionsを使う場合は、PO / SMまたはエンジニアが `workflow_dispatch` で対象ページを指定して実行する。  
追加の受信APIを作らずに始められるため、PI1のPOCに向いている。

```mermaid
flowchart LR
    PO[PO / SM<br/>pageIdを指定]
    GHA[GitHub Actions<br/>workflow_dispatch]
    SCRIPT[Python/Node.jsスクリプト]

    PO --> GHA
    GHA --> SCRIPT
```

GitHub Actions側の処理イメージ:

```yaml
name: Convert USM to Jira Draft

on:
  workflow_dispatch:
    inputs:
      confluence_page_id:
        description: "Confluence pageId"
        required: true
      confluence_version:
        description: "Confluence page version (optional)"
        required: false

jobs:
  convert:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: python scripts/convert_usm_to_jira.py
        env:
          CONFLUENCE_PAGE_ID: ${{ github.event.inputs.confluence_page_id }}
          CONFLUENCE_VERSION: ${{ github.event.inputs.confluence_version }}
          CONFLUENCE_TOKEN: ${{ secrets.CONFLUENCE_TOKEN }}
          JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}
          AI_API_KEY: ${{ secrets.AI_API_KEY }}
```

---

### 7.5 ポーリング起動パターン

ポーリング起動では、スクリプトが定期的にConfluence APIを呼び出し、`Ready for AI` のページだけを検出して処理する。

```mermaid
sequenceDiagram
    autonumber
    participant SCH as Scheduler<br/>cron / GitHub Actions schedule
    participant PY as Python/Node.jsスクリプト
    participant CF as Confluence
    participant AI as AI API
    participant JR as Jira API

    SCH->>PY: 定期実行
    PY->>CF: Ready for AIページ検索
    CF-->>PY: 対象ページ一覧
    loop 未処理ページごと
        PY->>CF: ページ本文取得
        CF-->>PY: USM本文
        PY->>AI: Draft候補生成
        AI-->>PY: AI結果
        PY->>JR: Draft登録 / コメント登録
        JR-->>PY: issueKey / commentId
        PY->>CF: 処理済みフラグを更新
    end
```

ポーリング条件の例:

| 条件 | 内容 |
|------|------|
| Confluenceラベル | `ready-for-ai` が付与されている |
| ページプロパティ | `aiConversionStatus = ready` |
| 未処理判定 | `pageId + version` がジョブストアに成功済みとして存在しない |
| 対象スペース | プロジェクト用Confluenceスペースに限定する |

---

### 7.6 Python/Node.jsスクリプトの責務

| 処理 | 内容 |
|------|------|
| 入力取得 | 手動起動時はpageId/version、ポーリング起動時は検索条件を受け取る |
| Confluence取得 | APIでUSMページ本文とメタ情報を取得する |
| 本文変換 | Confluence storage形式をMarkdownまたはプレーンテキストへ変換する |
| AI呼び出し | 変換前レビュー、USM構造抽出、Draft候補生成を依頼する |
| JSON検証 | AI出力がスキーマに合っているか確認する |
| Jira登録 | フィーチャー / ストーリー / タスク Draftを作成・更新する |
| コメント登録 | AI変換サマリー、警告、質問事項をJiraコメントに残す |
| ログ出力 | jobId、pageVersion、issueKey、エラーを記録する |

---

### 7.7 Ready for AIとの関係

Confluenceページ更新のたびにJira Draftを作ると、未完成のUSMまで変換されてしまう。  
そのため、Jira Draft登録はPO / SMが `Ready for AI` を設定した後に実行する。

```text
Confluenceページ保存
  → AI変換前レビューだけ実行
  → PO / SMが確認
  → Ready for AI設定
  → 手動起動またはポーリング起動でJira Draft登録スクリプト実行
```

---

### 7.8 POCから運用への移行

PI1のPOCでは、以下の順番で進める。

```text
Step 1: 手動起動
  PO / SMが対象pageIdを指定してGitHub Actionsを実行

Step 2: ポーリング起動
  スクリプトがReady for AIページを定期検出して処理

```

まず手動起動で変換品質とJira登録形式を固める。  
その後、運用負荷を下げるためにポーリング起動へ移行する。

---

## 8. AIプロンプト設計

### 8.1 変換前レビュー

```text
あなたはSAFeに詳しいPO支援AIです。
以下のConfluence USMを読み、Jira変換前に修正すべき点を洗い出してください。

確認観点:
- 入力ルール: Story ID、Role、Priority、Activity/Task/Story階層
- 記入観点: 粒度、抜け漏れ、PI方針との整合、対象業務との整合

出力:
- convertReady: true/false
- findings: 修正候補の一覧
- questions: PO/SMに確認すべき論点
- summary: PO/SM向け要約
```

### 8.2 Draft候補生成

```text
あなたはSAFeのバックログ作成支援AIです。
正規化済みUSMをもとに、Jira Draft登録用JSONを生成してください。

生成内容:
- フィーチャー
- ストーリー
- タスク
- 受け入れ基準
- 実装方法の候補
- テスト観点
- 初期SP候補
- 担当チーム候補

注意:
- 元のUSM IDを必ず保持する
- 不明点は推測で確定せず warnings に入れる
- Draft扱いであり、最終判断はPO/SMと開発チームが行う
```

---

## 9. Jira登録直前チェック

| チェック | 内容 | 失敗時 |
|----------|------|--------|
| 必須フィールド | project、issueType、summary、description、status | 登録を止めてジョブ失敗 |
| 親子関係 | Feature-Story-Taskのリンクが成立しているか | 登録を止めて警告 |
| USM ID重複 | 同じUSM IDのDraftが存在しないか | 既存Issueへ更新するかPO/SM判断 |
| 件数突合 | 正規化済みUSMのStory数と生成Story数が一致するか | 警告を付けて登録可否判断 |
| 権限 | Jira作成・更新・コメント権限があるか | ジョブ失敗 |

---

## 10. エラー・リトライ

| エラー | リトライ | 補足 |
|--------|----------|------|
| Confluence取得失敗 | あり | 一時障害想定。最大3回 |
| AI API失敗 | あり | タイムアウト、レート制限を考慮 |
| AI出力JSON不正 | あり | JSON修復プロンプトを1回実行 |
| Jira登録失敗 | あり | Issue単位で再実行できるようにする |
| Jira権限不足 | なし | 設定修正が必要 |
| 既存Issue重複 | なし | 自動判断せずPO/SM確認 |

---

## 11. 冪等性と再実行

Jira二重登録を防ぐため、以下をキーとして扱う。

| キー | 用途 |
|------|------|
| Confluence pageId + pageVersion | 同じ版の再変換判定 |
| USM ID | Storyの一意性 |
| externalId | Feature / Taskの一意性 |
| conversionJobId | 実行ログとの対応 |

再実行時の方針:

- 同じ `pageId + pageVersion` のジョブが成功済みなら、原則再登録しない
- 同じUSM IDのDraftが存在する場合は新規作成せず更新候補にする
- PO/SMが明示的に再生成を指示した場合のみ、既存Draftを更新する

---

## 12. セキュリティ・監査

| 観点 | 方針 |
|------|------|
| 認証情報 | Confluence / Jira / AI APIキーはSecret Manager等で管理する |
| 個人情報 | USMに個人情報が入らない運用にする。入る場合はマスキング対象 |
| AI送信範囲 | USM本文、PI方針、入力ルールに限定し、不要な顧客情報は送信しない |
| 監査ログ | pageId、version、approvedBy、AIモデル、jobId、Jira issueKeyを記録 |
| 変更履歴 | JiraコメントにAI生成・更新の履歴を残す |

---

## 13. 実装方式候補

| 方式 | 構成 | 向いている場面 |
|------|------|----------------|
| GitHub Actions | 手動起動またはschedule起動、Python/Nodeで処理 | POC、低コスト検証 |
| 社内バッチ | 定期実行でReady for AIページを検出 | ポーリング運用 |
| AWS Lambda | EventBridge scheduleで定期実行、AI API、Jira API | AWS基盤統合後の本番運用 |

PI1では、まずGitHub Actionsの手動起動でPOCを行い、次にscheduleまたは社内バッチによるポーリング起動へ移行するのが現実的。

---

*作成: 2026-06-07*
