# MCP セキュリティ設計ノート

> **作成日**: 2026-04-08
> **文脈**: claude.ai での会話を引き継ぎ。Obsidian × MCP 連携のセキュリティ設計について。

---

## 背景と問題意識

Obsidian で MCP（Model Context Protocol）を多用するようになったが、以下の懸念がある：

1. **情報流出リスク** — MCP 経由で AI にどこまで見えているのか
2. **コマンド操作権限** — ファイルシステムへのアクセス範囲
3. **行動指針の有無** — アシモフのロボット3原則のような厳格なルールはあるか

---

## 確認できたこと

### MCP のアクセス範囲

- MCP は **Vault 全体**（`OMCP_VAULT_PATH` に指定したパス配下すべて）にアクセスできる
- 「今開いているファイルだけ」ではない
- 具体的にアクセス可能なもの：
  - 全ファイル・フォルダの一覧（`list_files_in_vault`）
  - 各ファイルの全文テキスト（`get_file_contents`）
  - frontmatter（タグ、プロパティ）
  - Vault 横断テキスト検索（`search`）
- `[[wikilink]]` のリンク先も、Vault 内にあればアクセス範囲内
- Vault 外のファイル、OS 上の他のフォルダには **アクセス不可**

### AI 側の行動指針について

- Anthropic は「Constitutional AI」で安全性・誠実さ・有益さのバランスを取る設計
- アシモフの3原則のような単純明快なルール体系ではなく、技術的安全策と設計思想の**両輪**が必要
- MCP プロトコル自体はセキュリティを強制しない（実装側の責任）

---

## セキュリティ上の主要リスク

| リスク | 説明 |
|--------|------|
| Vault 全体露出 | フォルダ名に「Private」とつけても技術的制限にならない |
| APIキー漏洩 | config.json を公開リポジトリにコミットすると流出 |
| 悪意あるMCPサーバー | 2025年9月に PyPI で悪意あるパッケージが2週間検出されずメール流出した事例あり |
| Prompt Injection | MCP 経由で返されるデータに悪意ある指示が仕込まれる可能性 |
| Symlink 攻撃 | Vault 内の symlink が Vault 外を指す場合、範囲外のファイルが露出する |

---

## 設計方針：Vault 分離（推奨）

### ❌ ダメな構成（フォルダ名だけの分離）

```
Vault/
├── 01_Public/       ← MCP アクセス可…のつもり
├── 02_Private/      ← 実際には MCP からアクセス可能
└── 03_Archive/
```

→ Vault 全体を `OMCP_VAULT_PATH` に指定している限り、Private も丸見え。

### ✅ 推奨構成（物理的 Vault 分離）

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
- **今フォルダ構造を整理中なら、この設計を最初から組み込むのがベスト**

---

## ベストプラクティスまとめ

### 1. アクセス範囲を最小限に

- MCP 用と個人用で Vault を物理的に分離する
- パスワード・金融情報・個人日記は MCP 接続 Vault に置かない

### 2. API キーの管理

- `config.json` を公開リポジトリにコミットしない
- `.env` ファイルは `.gitignore` に含める
- API キーはパスワードマネージャーで管理

### 3. 信頼できる MCP サーバーのみ使用

- ソースコードが公開されていて、署名済みバイナリで配布されているものを選ぶ
- npm / PyPI の無名パッケージをそのまま入れない
- インストール前にGitHubのissueやスター数を確認

### 4. ローカル通信に限定

- MCP サーバーは `127.0.0.1` でのみ動作させる
- 外部ネットワークへの公開は不要
- TLS 暗号化が有効であることを確認

### 5. Vault 内の symlink に注意

- Vault 外を指す symlink があると、アクセス範囲外のファイルが露出する可能性
- Vault 内のリンク構成を定期的に確認

---

## 参考リソース

- [MCP Security Best Practices（公式仕様）](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices)
- [OWASP: Secure MCP Server Development Guide](https://genai.owasp.org/resource/a-practical-guide-for-secure-mcp-server-development/)
- [CoSAI: MCP Security Whitepaper](https://www.coalitionforsecureai.org/securing-the-ai-agent-revolution-a-practical-guide-to-mcp-security/)
- [Red Hat: MCP Security Risks and Controls](https://www.redhat.com/en/blog/model-context-protocol-mcp-understanding-security-risks-and-controls)

---

## TODO

- [x] Vault 分離の実施（Work / Personal）
- [x] MCP 設定の `OMCP_VAULT_PATH` を Work Vault のみに変更
- [ ] 現在の Vault 内に機密情報が含まれていないか棚卸し
- [ ] API キーの保管場所を確認・整理
- [ ] 使用中の MCP サーバーの信頼性を再確認
