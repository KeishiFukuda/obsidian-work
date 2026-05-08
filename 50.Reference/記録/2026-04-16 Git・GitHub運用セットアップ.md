---
title: Git・GitHub運用セットアップ
created: 2026-04-16
modified: 2026-04-16
status: 完了
category: 技術
tags:
  - git
  - GitHub
  - Obsidian
  - 運用設計
source: Claude
related:
  - "[[2026-04-07 開発環境整理レポート]]"
---

# Git・GitHub運用セットアップ（2026-04-16）

## 概要

Obsidian_Work Vaultをgitで管理し、GitHubのPrivateリポジトリに日次同期する運用を構築した。

## 実施内容

### 1. git初期化

`~/Documents/Obsidian_Work` にて `git init` を実行済み。

### 2. .gitignore作成

以下の内容で `.gitignore` を作成：

```
.obsidian/workspace.json
.obsidian/workspace-mobile.json
.trash/
.DS_Store
.claudian/
.claude/
```

- `workspace.json` — 開くたびに変わるため除外
- `.claudian/` `.claude/` — Claudeの作業ファイルのため除外
- `.obsidian/` 本体は含める（テーマ・プラグイン設定の環境再現に必要）

### 3. GitHubリポジトリ作成（gh CLI）

```bash
gh auth login                    # ブラウザ認証
gh repo create obsidian-work --private --source=. --push
```

- gh CLIが認証情報をmacOSキーチェーンに保存するため、PATの手動作成は不要
- リポジトリ作成・リモート設定・初回pushが1コマンドで完了

### 4. 日次同期コマンド

```bash
cd ~/Documents/Obsidian_Work && git add -A && git commit -m "$(date '+%Y-%m-%d') daily snapshot" && git push
```

- `git add -A` — 全変更をステージ（**これを忘れるとcommitできない**）
- `git commit` — ローカルに履歴保存
- `git push` — GitHubに送信

### 5. エイリアス設定（検討中）

`.zshrc` に以下を追加すると `obsync` 一発で同期可能：

```bash
alias obsync='git add -A && git commit -m "$(date +%Y-%m-%d) daily snapshot" && git push'
```

注意点：
- シングルクォート内にシングルクォートは入れ子にできないため、`date` のフォーマットからクォートを外す
- バッククォート（`` ` ``）ではなくシングルクォート（`'`）を使用すること

## git と gh の違い

| ツール | 役割 | 主な用途 |
|--------|------|----------|
| `git` | ファイルの変更管理 | add, commit, push, pull（日常操作） |
| `gh` | GitHubとのやり取り | リポジトリ作成, PR, Issue, 認証 |

日々の同期は `git` コマンド。`gh` の出番は初期設定時やIssue・Projects操作時。

## 今後の発展：GitHub Projects（カンバン）

タスクを「カード」にして **Todo → In Progress → Done** と列を移動させる管理手法。

### Obsidianとの組み合わせ案

- **アイデア段階** — 思いついたテーマをIssueとして登録
- **執筆中** — 書き進めているノートを「In Progress」に移動
- **完了** — 考察がまとまったら「Done」へ

```bash
gh project create --title "Webアプリ開発" --owner @me
gh issue create --title "テーマ名" --body "ノートへのリンクや概要"
```

### 段階的な導入計画

1. **今** — `obsync` で日次バックアップ
2. **慣れたら** — GitHub Issuesでタスク・考察テーマ管理
3. **さらに発展** — GitHub Projectsでカンバン運用

## 関連ノート

- [[2026-04-07 開発環境整理レポート]]
- [[現在の開発環境整理]]
