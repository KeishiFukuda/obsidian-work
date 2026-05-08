---
title: "MCP セキュリティ設計ノート"
created: 2026-04-08
modified: 2026-04-08
tags: [dev-report, MCP, セキュリティ]
project: Obsidian × MCP セキュリティ設計
status: 進行中
related:
  - "[[20.Ideas/思想・対話/要約・整理/AI・技術/Claude Opus 4.7 — リーク情報と競合分析]]"
  - "[[90.Archive/Dev report/2026-04-11]]"
---

# MCP セキュリティ設計ノート

## プロジェクト

Obsidian × MCP 連携のセキュリティ設計

## 目的・背景

MCP（Model Context Protocol）を多用するようになり、以下の懸念を整理する：

1. **情報流出リスク** — MCP 経由で AI にどこまで見えているのか
2. **コマンド操作権限** — ファイルシステムへのアクセス範囲
3. **行動指針の有無** — アシモフのロボット3原則のような厳格なルールはあるか

> **文脈**: claude.ai での会話を引き継ぎ。

---

## 作業内容

### 1. MCP のアクセス範囲の調査

**対象ファイル**: MCP 設定ファイル（`config.json`）
**変更内容**: アクセス範囲の確認・ドキュメント化

- MCP は **Vault 全体**（`OMCP_VAULT_PATH` に指定したパス配下すべて）にアクセスできる
- 「今開いているファイルだけ」ではない
- 具体的にアクセス可能なもの：
  - 全ファイル・フォルダの一覧（`list_files_in_vault`）
  - 各ファイルの全文テキスト（`get_file_contents`）
  - frontmatter（タグ、プロパティ）
  - Vault 横断テキスト検索（`search`）
- `[[wikilink]]` のリンク先も、Vault 内にあればアクセス範囲内
- Vault 外のファイル、OS 上の他のフォルダには **アクセス不可**

**結果**: MCP はフォルダ名による論理分離では制限できないことを確認

### 2. AI 側の行動指針の調査

**対象ファイル**: なし（リサーチ）
**変更内容**: Anthropic の安全性設計を調査

- Anthropic は「Constitutional AI」で安全性・誠実さ・有益さのバランスを取る設計
- アシモフの3原則のような単純明快なルール体系ではなく、技術的安全策と設計思想の**両輪**が必要
- MCP プロトコル自体はセキュリティを強制しない（実装側の責任）

**結果**: プロトコルレベルでの保証はなく、利用者側の設計が重要

### 3. セキュリティリスクの棚卸し

**対象ファイル**: なし（設計検討）
**変更内容**: 主要リスクの洗い出しと対策方針の策定

| リスク | 説明 |
|--------|------|
| Vault 全体露出 | フォルダ名に「Private」とつけても技術的制限にならない |
| APIキー漏洩 | config.json を公開リポジトリにコミットすると流出 |
| 悪意あるMCPサーバー | 2025年9月に PyPI で悪意あるパッケージが2週間検出されずメール流出した事例あり |
| Prompt Injection | MCP 経由で返されるデータに悪意ある指示が仕込まれる可能性 |
| Symlink 攻撃 | Vault 内の symlink が Vault 外を指す場合、範囲外のファイルが露出する |

**結果**: 5つの主要リスクを特定し、対策方針を策定

### 4. Vault 分離設計（推奨構成の策定）

**対象ファイル**: Vault 構成全体
**変更内容**: 物理的 Vault 分離の設計

**❌ ダメな構成（フォルダ名だけの分離）：**

```
Vault/
├── 01_Public/       ← MCP アクセス可…のつもり
├── 02_Private/      ← 実際には MCP からアクセス可能
└── 03_Archive/
```

→ Vault 全体を `OMCP_VAULT_PATH` に指定している限り、Private も丸見え。

**✅ 推奨構成（物理的 Vault 分離）：**

```
~/Vaults/
├── Work/            ← MCP 接続先（OMCP_VAULT_PATH をここに設定）
│   ├── Projects/
│   ├── Notes/
│   └── Templates/
└── Personal/        ← MCP 非接続・完全独立
    ├── Journal/
    ├── Finance/
    └── Credentials/
```

- Obsidian は複数 Vault を切り替えて使える
- MCP 設定で `Work/` のみ指定 → `Personal/` には物理的にアクセス不可

**結果**: Work / Personal の物理分離を推奨構成として策定

---

## 発生した問題・エラー

| 問題 | 原因 | 解決策 |
|---|---|---|
| フォルダ名での分離が無意味 | MCP は `OMCP_VAULT_PATH` 配下全体にアクセスする | Vault 自体を物理的に分離する |

## 動作確認

- [x] MCP のアクセス範囲を確認
- [x] セキュリティリスクの洗い出し
- [x] 推奨構成の設計
- [ ] Vault 分離の実施
- [ ] MCP 設定の変更

## 学んだこと・メモ

- MCP プロトコル自体にはセキュリティ機構がない — 実装側・利用者側の責任
- フォルダ名による「論理分離」はセキュリティ対策にならない
- 物理的な Vault 分離が最も確実な防御策
- API キー管理と信頼できる MCP サーバーの選定も重要

## 次のアクション

- [ ] Vault 分離の実施（Work / Personal）
- [ ] MCP 設定の `OMCP_VAULT_PATH` を Work Vault のみに変更
- [ ] 現在の Vault 内に機密情報が含まれていないか棚卸し
- [ ] API キーの保管場所を確認・整理
- [ ] 使用中の MCP サーバーの信頼性を再確認

## 関連リンク

- [[20.Ideas/思想・対話/要約・整理/AI・技術/Claude Opus 4.7 — リーク情報と競合分析]]
- [[90.Archive/Dev report/2026-04-11]]
- [MCP Security Best Practices（公式仕様）](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices)
- [OWASP: Secure MCP Server Development Guide](https://genai.owasp.org/resource/a-practical-guide-for-secure-mcp-server-development/)
- [CoSAI: MCP Security Whitepaper](https://www.coalitionforsecureai.org/securing-the-ai-agent-revolution-a-practical-guide-to-mcp-security/)
- [Red Hat: MCP Security Risks and Controls](https://www.redhat.com/en/blog/model-context-protocol-mcp-understanding-security-risks-and-controls)
