# 📚 Obsidian Vault - アイデア倉庫

**Status**: ✅ Fully Organized & Automated (2026-04-08)

## 🎯 目的

このVaultは**アイデア倉庫**として機能します。
- AI との対話録や思想的な考察
- 音楽活動の記録（演奏会、楽譜、音源）
- 日々のメモやアイデア、技術記録
- 開発環境・ターミナル操作の学習ログ

---

## 📂 フォルダ構造

```
/
├── 00.Home/               ← ダッシュボード・テンプレート
│   └── _Templates/        ← ノート作成テンプレート（3種）
├── 10.Daily/              ← デイリーノート（YYYY/YYYY-MM/ 形式）
├── 1行メモ/               ← 短い1行メモ・走り書き
├── 20.Ideas/              ← アイデア・思想（メインコンテンツ）
│   ├── 思想・対話/        ← AI対話録・長文考察
│   ├── 思想断片/          ← 短いメモ・断片的なアイデア
│   └── 行動指針/          ← 自己啓発・行動メモ（空）
├── 30.Music/              ← 音楽関連
│   ├── 演奏活動/          ← 演奏会記録・プロフィール
│   ├── 楽譜/              ← PDFスコア・分析資料
│   └── 音源/              ← 録音ファイル（.m4a）＆対応ノート
├── 40.People/             ← 人名・連絡先
├── 50.Reference/          ← 参考資料
│   ├── メール/            ← メール下書き（3件）
│   ├── 記録/              ← 技術ログ・作業レポート（6件）
│   └── ブックマーク/      ← リンク集（空）
├── 60.Assets/             ← PDF・画像アセット
├── 80.Private/            ← 機密情報（パスワード等）（空）
├── 90.Archive/            ← ログ・自動化スクリプト
│   ├── _scripts/          ← Python スクリプト・ガイド
│   ├── cleanup/           ← 整理済み不要ファイル
│   └── tech-logs/         ← 技術ログアーカイブ（空）
├── Apple Notes/           ← Apple Notes インポート用フォルダ（空）
├── .claude/               ← Claude Code 設定・スキル・フック
└── .claudian/             ← Claudian プラグイン設定・セッション
```

---

## 🏠 クイックスタート

### 1. **ダッシュボードを開く**
→ [[00.Home/Home|00.Home/Home.md]] をクリック

### 2. **新しいアイデアを追加**
テンプレートを使って新規ノートを作成:
```
File → New file from template → アイデア
```
または `Ctrl+P` で `00.Home/_Templates/アイデア.md` を複製

### 3. **デイリーノートを開く**
`Cmd+T` で今日の日付を入力するか、
[[10.Daily/2026/2026-04/2026-04-08|デイリーノート]] を開く

### 4. **アイデアを検索・閲覧**
- [[20.Ideas/Ideas|20.Ideas/Ideas.base]] (Obsidian Bases テーブルビュー)
- 進行中のアイデアをフィルタ表示

---

## 📋 フロントマター標準規格

すべてのノートに以下のメタデータが付与されています:

```yaml
---
title: "ノートのタイトル"
created: 2026-04-06
modified: 2026-04-06
status: 未検討 | 検討中 | 進行中 | 完了 | 廃棄
category: 思想 | 音楽 | 技術 | 人間関係 | 投資 | 日常
tags: [tag1, tag2]
source: "Apple Notes" | "作成" | etc
related: []
---
```

**ステータスの意味:**
- `未検討`: 新規・未確認
- `検討中`: レビュー中
- `進行中`: 実装・執筆中
- `完了`: 完成
- `廃棄`: 不要・棚上げ

---

## 🔄 自動化・スクリプト

`90.Archive/_scripts/` に以下のスクリプトが配置されています:

### Python スクリプト

| スクリプト | 用途 | 使い方 |
|-----------|------|--------|
| `organize.py` | ファイル分類・移動 | `python3 organize.py --dry-run` / `--execute` |
| `sort_apple_notes.py` | Apple Notes 仕分け | `python3 sort_apple_notes.py --dry-run` |
| `add_frontmatter.py` | フロントマター自動付与 | `python3 add_frontmatter.py` / `--execute` |
| `update_dashboard.py` | ダッシュボード統計更新 | 自動実行（Cron） |
| `update_dev_env.py` | 開発環境情報の自動収集 | 自動実行（Cron） |

### Claude Code 連携

- **作業ログ自動記録**: Claude Code のセッション終了時に作業ログを自動保存（Stop フック）
- **カスタムスキル**: `work-log`（作業ログ記録）、`dialogue-log`（対話録保存）
- **設定**: `.claude/settings.json` で管理

---

## 📊 Obsidian Bases

[[20.Ideas/Ideas|Ideas.base]] で以下のビューが利用可能:

- **進行中**: `status = 進行中` でフィルタ
- **検討中**: `status = 検討中` でフィルタ
- **すべてのアイデア**: 全件表示（作成日降順）

---

## 🎵 音楽関連

- [[30.Music/演奏活動|🎻 演奏活動]]: 演奏会記録・プロフィール（6ノート）
- [[30.Music/楽譜|📜 楽譜]]: PDFスコア・分析資料（4ファイル）
- [[30.Music/音源|🔊 音源]]: 録音ファイル（.m4a）と対応ノート（6ファイル）

**ファイルリンク（wikiリンク）の特徴:**
`[[filename.pdf]]` 形式のリンクはファイル名に基づくため、
ファイルを移動してもリンクは自動的に機能します。

---

## 🔐 セキュリティ

- 機密情報（パスワード等）は `80.Private/` に配置
- `.obsidian/` の設定は保護されています
- リモートバックアップ前に機密ファイルを除外してください

---

## 📈 統計情報

### フォルダ別ファイル数

| フォルダ | ファイル数 | 内容 |
|---------|----------|------|
| 00.Home | 4 | ダッシュボード + テンプレート3種 |
| 10.Daily | 4 | デイリーノート（04-05〜04-08） |
| 1行メモ | 12 | 短い走り書きメモ |
| 20.Ideas | 79 | 思想・対話(5) + 思想断片(72) + Ideas.base + MOC |
| 30.Music | 16 | 演奏活動(6) + 楽譜(4) + 音源(6) |
| 40.People | 1 | 人名・連絡先 |
| 50.Reference | 9 | メール(3) + 記録(6) |
| 60.Assets | 8 | PDF・画像アセット |
| 80.Private | 0 | パスワード・機密情報（空） |
| 90.Archive | 13 | スクリプト(10) + cleanup(2) + その他(1) |
| ルート | 4 | README、開発環境ノート等 |
| **合計** | **150** | |

---

## 🛠️ トラブルシューティング

### Q: wikiリンク `[[filename]]` が機能しない
→ ファイル名にスペースがないか、拡張子が含まれていないか確認

### Q: Basesビューが表示されない
→ Obsidian の Bases プラグイン（コアプラグイン）が有効か確認

### Q: 新規ノートにフロントマターが付与されない
→ テンプレートから作成しているか、手動で付与が必要か確認

### Q: Claude Code の作業ログが記録されない
→ `.claude/settings.json` の hooks 設定と `.claude/hooks/work-log-stop.sh` の実行権限を確認

---

## 📚 参考資料

- [[90.Archive/_scripts/ORGANIZATION_REPORT.txt|整理完了レポート]]
- [[90.Archive/_scripts/organize_log.txt|自動化ログ]]
- [[90.Archive/_scripts/sort_apple_notes_log.txt|仕分けログ]]
- [[90.Archive/_scripts/SCHEDULING_GUIDE|スケジューリングガイド]]
- [[90.Archive/_scripts/CRON_QUICK_REFERENCE.txt|Cron クイックリファレンス]]
- [[現在の開発環境整理|開発環境 現状報告書]]

---

## 📝 更新履歴

| 日付 | 内容 |
|------|------|
| 2026-04-06 | Vault 構造の大規模再編、フロントマター標準化、自動化スクリプト導入 |
| 2026-04-07 | 開発環境の整理・.zshrc 最適化、Claude Code スキル・フック導入 |
| 2026-04-08 | ターミナル学習記録、zshプロンプトカスタマイズ、開発環境ノート自動更新設定、MCP セキュリティ設計ノート追加、ダッシュボード＆README 統計更新 |

---

**Last Updated**: 2026-04-08
**Vault Status**: ✅ Ready for daily use
