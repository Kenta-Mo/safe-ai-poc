# AI駆動型開発フロー設計書
## USM（Confluence）→ バックログ（Jira）自動化

> 作成日: 2026-06-07

---

## 1. 全体システム構成図

```
┌─────────────────────────────────────────────────────────────────┐
│  ユーザー部門                                                    │
│  └── Confluence でUSM作成                                       │
│       （Activity / Task / Story を付箋形式で記載）              │
└──────────────────┬──────────────────────────────────────────────┘
                   │ Confluence API / 手動起動・ポーリング
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│  AI処理レイヤー（GitHub Copilot / Azure OpenAI / AWS Bedrock）  │
│                                                                 │
│  ① Confluenceページ取得                                         │
│  ② 構造解析（Activity / Task / Story に分類）                   │
│  ③ Epic / Feature / Story に変換                                │
│  ④ 優先度・SP・担当チームを推定付与                              │
│  ⑤ Jira チケット形式に整形                                      │
└──────────────────┬──────────────────────────────────────────────┘
                   │ Jira REST API
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│  Jira（SAFeプロジェクト構成）                                    │
│  └── Portfolio（Epic）                                          │
│       └── Scrum Board（Feature / Story）                        │
│            └── Sprint（割り当て済みStory）                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. 業務フロー（5ステップ）

```
Step 1: USM作成（ユーザー部門）
  Confluence の専用テンプレートページに
  Activity / Task / Story を記入する
  └── 記入ルール：「〜したい」形式・ロール明記

         ↓ 手動起動（PO/SM）またはポーリング検出（Ready for AI）

Step 2: AI解析・変換（自動）
  GitHub Copilot / GPT-5 / Claude Sonnet が
  ・Activity → Epic に変換
  ・Task    → Feature に変換
  ・Story   → User Story に変換
  ・優先度・SP・担当チーム（AWS/SF-A/SF-B）を推定付与

         ↓ レビュー依頼通知（Jira コメント・メンション）

Step 3: レビュー・承認（PO / スクラムマスター）
  AIが生成したバックログ草案を
  ConfluenceまたはSlackで確認・修正・承認
  └── 修正はAIに再生成を依頼できる

         ↓ 承認ボタン押下

Step 4: Jiraへ自動登録（自動）
  承認済みのEpic / Feature / Story を
  Jira REST APIで一括登録
  ・スプリント割り当て
  ・チームラベル付与
  ・依存関係設定

         ↓

Step 5: 開発・更新（開発チーム）
  Jiraで進捗管理しながら開発
  ・ステータス更新 → Confluenceの仕様書に反映（双方向同期）
  ・完了Story → 画面仕様書を自動更新（Copilot CLI活用）
```

---

## 3. 技術コンポーネント選定

### 3.1 AIエンジン選択肢

| 選択肢 | メリット | デメリット | 推奨度 |
|--------|---------|-----------|:------:|
| **GitHub Copilot** | すでに契約済み・VSCode連携 | バッチ処理に不向き | ★★★ |
| **GPT-5 / Claude Sonnet** | 最新モデル・高精度変換 | コスト・API契約が必要 | ★★★ |
| AWS Bedrock (Claude) | AWSチームと統合しやすい | Salesforce連携は別途 | ★★ |

> **推奨**: GitHub Copilot（開発支援）+ Azure OpenAI（バッチ変換処理）の併用

---

### 3.2 連携ツール構成

| ツール | 役割 | 接続方法 |
|--------|------|---------|
| Confluence | USM作成・仕様書管理 | REST API |
| Jira | バックログ・スプリント管理 | REST API |
| GitHub Copilot CLI | AI変換・ファイル生成 | CLI / VS Code |
| Jira コメント / メンション | レビュー通知・承認フロー | Jira API |
| Python / Node.js | 連携スクリプト | Lambda / GitHub Actions |

---

### 3.3 自動化パイプライン構成（2パターン）

#### パターンA: GitHub Actions手動起動（シンプル・低コスト / PI1 POC向け）
```
PO / SMが対象pageIdを指定
  → GitHub Actions Workflow 手動実行
  → Python スクリプト + OpenAI API で変換
  → Jira API でチケット登録
  → Jira コメントで PO / SM にメンション通知
```

#### パターンB: ポーリング起動（運用移行向け）
```
定期実行（GitHub Actions schedule / バッチ / Lambda）
  → Confluence APIでReady for AIページを検索
  → Python / Node.js スクリプトで変換
  → AI API
  → Jira API でDraft登録・メンション通知
```

> **PI1推奨**: パターンA（GitHub Actions手動起動）でPOC → 運用が固まったらパターンB（ポーリング起動）へ移行

---

## 4. Confluenceテンプレート設計

### USM記載ルール（AIが読み取りやすくするため）

```markdown
## Activity: 架電・受電
### Task: 架電リストを管理する
- Story: [オペレーター] 今日架電すべき顧客リストを一覧で見たい（優先度: High）
- Story: [オペレーター] リストからワンクリックで架電したい（優先度: High）

### Task: 架電結果を記録する
- Story: [オペレーター] 不在時にコールバック予定を登録したい（優先度: Medium）
```

**記載ルール（チームへの周知事項）**:
1. Storyは `[ロール] 〜したい` の形式で書く
2. 優先度は `High / Medium / Low` で明記
3. ActivityとTaskの見出しレベルを統一（H2/H3）
4. 1ページ = 1業務（法人営業・個人営業等を分ける）

---

## 5. Jiraプロジェクト設計（SAFe構成）

```
Jira Software（SAFeテンプレート）
│
├── Portfolio Board
│   └── Epic（E1 / E2 / E3 ...）
│
├── Program Board
│   └── Feature（F1-1 / F1-2 ...）
│       ├── チームラベル: AWS / SF-A / SF-B
│       └── PI label: PI1 / PI2 ...
│
└── Scrum Boards（チーム別）
    ├── SF-B Board（個人営業担当）
    │   └── Sprint 1 / 2 / 3
    ├── SF-A Board（法人担当 ← PI2以降）
    └── AWS Board（基盤担当）
```

### カスタムフィールド（Jira）

| フィールド名 | 型 | 値例 |
|------------|-----|------|
| PI | ラベル | PI1 / PI2 / PI3 |
| 担当チーム | ラベル | AWS / SF-A / SF-B |
| USM ID | テキスト | USM-CS-001 |
| ビジネス価値 | 数値 | 1〜100 |
| 依存Feature | リンク | F1-1 → F1-4 |

---

## 6. AIプロンプト設計（変換処理の核心）

### Confluence → Jira 変換プロンプト例

```
あなたはSAFeのプロダクトオーナーです。
以下のConfluenceページのユーザーストーリーマップを読み取り、
Jiraのバックログ形式（Epic/Feature/Story）に変換してください。

【変換ルール】
- Activity → Epic（ビジネス仮説を1文で生成）
- Task → Feature（受け入れ条件を3項目生成）
- Story → User Story（As a/I want/So that形式に変換）
- Story Pointsは1/2/3/5/8/13で推定（複雑さベース）
- 担当チーム: Salesforce設定→SF-B、AWS/CTI→AWS、法人→SF-A
- 優先度High→Sprint1、Medium→Sprint2、Low→Sprint3

【出力形式】JSON（Jira API インポート形式）

【入力】
{confluenceページの本文}
```

---

## 7. 期待効果

| 指標 | 手動の場合 | AI活用後 | 削減率 |
|------|----------|---------|:------:|
| USM→バックログ変換工数 | 2日 | 2時間 | **75%** |
| Story作成品質のばらつき | 大 | 小（テンプレート統一） | — |
| PIプランニング準備時間 | 3日 | 1日 | **67%** |
| バックログ更新反映時間 | 翌日 | リアルタイム | — |

---

## 8. 実装ロードマップ

| フェーズ | 内容 | 期間 | 担当 |
|---------|------|:----:|------|
| **Phase 0** | Confluenceテンプレート整備・記載ルール周知 | 1週間 | PO / SM |
| **Phase 1** | GitHub Actions手動起動 + Python スクリプトでPOC | 2週間 | SF-B + AWS |
| **Phase 2** | Ready for AIページのポーリング検出・Jira Draft登録 | 2週間 | 全チーム |
| **Phase 3** | 必要に応じてLambda化・承認フロー高度化 | PI2以降 | AWS |

---

*作成: 2026-06-07 ｜ AI生成たたき台 ｜ チームでレビュー推奨*
