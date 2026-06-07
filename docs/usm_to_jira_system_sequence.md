# USMからJira Draft登録までのシステム処理フロー

> 対象範囲: PO / SMがUSMテンプレートを準備し、業務担当者がConfluenceにUSMを記入し、PO / SMの変換開始承認後に、AIがJiraへDraftバックログを登録するまで。

---

## 0. PO / SM向けの読み方

このフローでPO / SMが判断するポイントは、主に次の3つ。

- 手動起動またはポーリング起動でAIの変換前レビューを実行する
- AIの変換前レビュー結果を見て、業務担当者へ修正を依頼するか判断する
- 変換してよい状態になったら、Confluence上で `Ready for AI` を設定する
- Jira Draft登録後、質問・指摘をJiraコメントで返し、AIに修正案を反映させる

---

## 1. システム処理フロー図

横軸は登場人物、縦軸は時系列を表す。  
システムにはConfluence、変換オーケストレーター、検証処理、Jiraを含める。

```mermaid
sequenceDiagram
    autonumber
    participant PO as PO / SM
    participant User as 業務担当者
    participant System as システム<br/>Confluence・Jira・連携基盤
    participant AI as AI<br/>変換エンジン

    PO->>System: USMテンプレートを作成<br/>入力ルール・対象業務・PI方針を設定
    PO->>User: USM作成を依頼<br/>対象業務・期限・記入観点を共有
    User->>System: USMを記入・保存<br/>Activity / Task / Story
    PO->>System: 手動起動またはポーリング起動<br/>対象USMを指定・検出

    AI->>System: USMページ本文を取得
    System-->>AI: USM本文・メタ情報を返却
    AI->>AI: 変換前レビュー<br/>入力ルール・記入観点をチェック
    AI-->>PO: AIレビュー結果を通知<br/>修正候補・不足項目・変換可否

    PO->>User: 必要に応じて修正依頼<br/>修正不要ならスキップ
    User->>System: 修正がある場合はUSMを再保存
    PO->>System: 再レビューを手動起動<br/>またはポーリングで再検出
    AI->>System: 修正版USMページ本文を取得
    System-->>AI: 修正版USM本文・メタ情報を返却
    AI->>AI: 入力ルール・記入観点を再チェック
    AI-->>PO: 再レビュー結果を通知

    PO->>System: 変換開始OKならReady for AIを設定
    PO->>System: Draft登録を手動起動<br/>またはポーリングでReadyを検出
    System->>System: 変換ジョブ開始
    System->>System: Confluenceページ本文・メタ情報取得
    System->>AI: USM本文と入力ルールを渡す
    AI->>AI: Activity / Task / Storyを抽出
    AI-->>System: 正規化済みUSMを返却
    System->>AI: 正規化済みUSMと変換ルールを渡す
    AI->>AI: フィーチャー / ストーリー / タスクへ整理・分解
    AI->>AI: 受け入れ基準を追記
    AI->>AI: 実装方法やテスト観点を提案
    AI-->>System: Jira Draft候補JSONを返却

    System->>System: Jira登録直前チェック<br/>親子関係・既存Issue重複・必須フィールド・権限
    System->>System: フィーチャー / ストーリー / タスク Draft登録
    System->>System: AI変換サマリーをJiraコメント登録
    System-->>PO: Jira Draftレビュー依頼通知
    PO->>System: Draft確認開始<br/>In Reviewへ更新
    PO->>System: 質問・指摘をJiraコメントに記入
    System-->>AI: 質問・指摘内容を連携
    AI->>AI: 内容を分析<br/>修正案・回答案を生成
    AI-->>System: 更新案を返却
    System->>System: Draftを更新<br/>コメントに回答案を追記
    System-->>PO: 更新完了を通知
```

---

## 1.1 判断ポイント

| 判断 | 判定者 / 処理主体 | OKの場合 | NGの場合 |
|------|-------------------|----------|----------|
| 修正が必要か | PO / SM | Ready for AIを設定 | 業務担当者へ修正依頼 |
| 事前チェック結果は許容できるか | PO / SM | Ready for AIを設定 | 業務担当者へ修正依頼 |
| Draftレビュー開始 | PO / SM | In Reviewへ更新 | 必要に応じてReworkへ更新 |

---

## 2. 処理ステップ詳細

| Step | 処理 | 実行主体 | 入力 | 出力 |
|------|------|----------|------|------|
| 1 | テンプレート準備 | PO / SM | 対象業務、PI方針、入力ルール | Confluence USMテンプレート |
| 2 | USM作成依頼 | PO / SM | 対象業務、期限、記入観点 | 業務担当者への依頼 |
| 3 | USM保存 | Confluence | 業務担当者のUSMページ | Confluence上にUSMが保存される |
| 4 | 変換前レビュー | AI変換エンジン | USM本文、入力ルール、PI方針 | 事前チェック結果、修正候補、不足項目、変換可否 |
| 5 | 変換判断 | PO / SM | AIレビュー結果 | 修正依頼または変換開始承認 |
| 6 | 変換開始フラグ設定 | PO / SM | AIレビュー済みUSM | Ready for AI状態 |
| 7 | ジョブ開始 | 変換オーケストレーター | pageId、version、承認者 | 変換ジョブID |
| 8 | ページ取得 | 変換オーケストレーター | pageId、version | USM本文、メタ情報 |
| 9 | USM構造抽出 | AI変換エンジン | 変換前レビュー済みUSM | Activity / Task / Story、正規化済みUSM |
| 10 | 入力結果記録 | 変換オーケストレーター | AIの抽出結果 | 正規化済みUSM |
| 11 | AI変換 | AI変換エンジン | 正規化済みUSM、変換ルール、PI方針 | Jira Draft候補JSON |
| 12 | Jira登録直前チェック | 変換オーケストレーター / Jira | Draft候補JSON | 登録可能JSON、警告一覧 |
| 13 | Jira Draft登録 | 変換オーケストレーター | 登録可能JSON | Jira Issue Keys |
| 14 | レビュー通知 | Jira | Issue Keys、メンション | PO / SM通知 |
| 15 | 質問・指摘入力 | PO / SM | Jira Draft、AI変換サマリー | Jiraコメント |
| 16 | 指摘取り込み | AI変換エンジン | Jiraコメント、対象Draft | 修正案、回答案 |
| 17 | Draft更新 | 変換オーケストレーター / Jira | AIの修正案、回答案 | 更新済みDraft、回答コメント |

---

## 3. 主要コンポーネント

| コンポーネント | 役割 |
|----------------|------|
| PO / SM | USMテンプレート準備、AIレビュー結果に基づく変換判断、変換開始承認、Jira Draftレビューを行う |
| 業務担当者 | ConfluenceにUSMを記入し、PO / SMからの修正依頼に対応する |
| Confluence | USMの正本。業務担当者がActivity / Task / Storyを記入する |
| 変換オーケストレーター | ページ取得、AI呼び出し、Jira登録直前チェック、Jira登録、通知を制御する |
| AI変換エンジン | 手動起動またはポーリング起動により、事前チェックを含む変換前レビュー、USM構造抽出、フィーチャー / ストーリー / タスク草案への整理を行う |
| 検証・正規化処理 | Jira登録直前に、親子関係、既存Issue重複、Jira必須フィールド、登録可否をチェックする |
| Jira | Draftバックログの正本。レビュー、承認、Ready化を行う |

---

## 4. 登録されるJira Draftの親子関係

```mermaid
flowchart TB
    E[Epic Draft<br/>Activity由来]
    F[Feature Draft<br/>Task由来]
    S[Story Draft<br/>Story由来]

    E --> F
    F --> S
```

---

## 5. AI変換前レビューで洗い出す事前チェック

| 観点 | チェック対象 |
|------|--------------|
| 必須項目 | Story ID、Role、Priority、Activity、Task、Story本文、業務区分、PI対象 |
| 構造・形式 | Activity / Task / Storyの階層、Story ID重複、採番形式、Priority表記ゆれ、Role表記ゆれ |
| スコープ | PI方針との矛盾、対象業務外Storyの混入、MVP対象外候補、優先度とPI割当の矛盾 |
| 品質・粒度 | Storyが大きすぎる、TaskとStoryが同粒度、Storyが機能名だけ、業務価値が弱い |
| 変換前提 | Epic変換元のActivity有無、Feature変換元のTask有無、担当チーム推定に必要な情報 |

---

## 6. Jira登録直前チェック

| 観点 | チェック対象 | 理由 |
|------|--------------|------|
| 親子関係 | Epic / Feature / Storyのリンクが成立しているか | AI変換後の構造崩れを防ぐ |
| Jira必須フィールド | Summary、Description、Issue Type、Project、Statusなど | Jira設定変更に備える |
| 既存Issue重複 | 同じUSM ID、類似Summary、既存Draft | 二重登録を防ぐ |
| API権限 | 登録ユーザーがIssue作成・リンク作成できるか | 実行時にしか確定しない |
| 件数突合 | USM上のStory数と生成Draft数が一致するか | 生成漏れを検知する |

---

## 7. エラー・警告パターン

| パターン | 処理 | Jira登録 |
|----------|------|----------|
| Confluenceページ取得失敗 | リトライ後、失敗通知 | しない |
| Activity / Task構造が崩れている | AI変換前レビューで洗い出し、PO / SM判断 | PO / SM判断による |
| Story IDがない | AI変換前レビューで洗い出し、PO / SM判断 | PO / SM判断による |
| Roleがない | AI変換前レビューで洗い出し、PO / SM判断 | PO / SM判断による |
| Priorityがない | AI変換前レビューで洗い出し、PO / SM判断 | PO / SM判断による |
| 重複候補あり | 重複候補リンクをコメント | する |
| SPが13相当以上 | 分割推奨コメント | する |
| PI方針と矛盾 | スコープ警告コメント | する |

---

## 8. Jiraコメント例

```text
AI変換によりUSMからDraftバックログを生成しました。

Source:
- Confluence: USM 個人営業
- Page Version: 12

Generated:
- Epics: 3
- Features: 10
- Stories: 22

Warnings:
- USM-CS-004: AWS Connect連携が必要です。AWSチーム依存を確認してください。
- USM-CS-008: おすすめ商品提示ロジックが未確定です。Business Ruleを確認してください。
- USM-CS-022: 架電禁止時間帯は法令・社内規定確認が必要です。

@PO @SM レビューをお願いします。
```

---

## 9. Draft登録時に保持するトレーサビリティ

| 項目 | 用途 |
|------|------|
| USM ID | Confluence上のStoryとの対応付け |
| Confluence Page URL | 元ページへの参照 |
| Confluence Page Version | どの版から生成したかの証跡 |
| AI変換ジョブID | 変換処理ログとの対応付け |
| Generated By | AI生成であることの明示 |
| Initial Story Points | AI推定値。開発チーム見積と区別する |
| Team Candidate | AI推定の担当チーム。SM / RTEが補正する |
| AI Warnings | レビュー時の確認事項 |

---

*作成: 2026-06-07*
