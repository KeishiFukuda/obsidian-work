---
title: Homebrew・VSCode整理とJava環境修正
created: 2026-04-07
modified: 2026-04-07
status: 完了
category: 整理
tags:
  - Homebrew
  - Java
  - VSCode
  - 開発環境
source: Claude Code
related:
  - "[[現在の開発環境整理]]"
  - "[[50.Reference/記録/2026-04-07 開発環境整理レポート]]"
---

# Homebrew・VSCode整理とJava環境修正（2026-04-07）

## 概要

Homebrew の不要な formula を調査・削除し、VS Code の不要な拡張を除去した。加えて、OpenJDK 11 の `JAVA_HOME` 未設定とシステムJavaラッパー未連携の問題を修正した。

## 実施内容

### 1. Homebrew 不要 formula の調査と削除

`brew leaves`、`brew uses --installed`、`brew autoremove --dry-run` 等で依存関係を分析し、以下を削除した。

#### 孤立した依存パッケージ（`brew autoremove` で削除）

| Formula | 理由 |
|---------|------|
| `icu4c@77` | 非推奨（2026-10-30 無効化予定）、どこからも未依存 |
| `jansson` | どこからも未依存 |

#### 未使用パッケージ（手動削除）

| Formula | 理由 |
|---------|------|
| `cask` | Emacs パッケージマネージャ。設定ファイルなし、使用履歴なし |
| `emacs` | `.emacs.d/` はほぼ空、シェル履歴で使用 0 件。Neovim / Vim で代替 |
| `powershell` | シェル履歴で使用 0 件。macOS での用途なし |

#### 連鎖的に自動削除されたもの（9個）

`gnutls`, `nettle`, `p11-kit`, `libtasn1`, `libevent`, `libnghttp2`, `libidn2`, `unbound`, `tree-sitter@0.25`

#### `coreutils` の再インストール

`cask` 削除時に連鎖削除されたため、GNU コマンド群として必要なので再インストールした。

#### 結果

- Formula 数: **76個 → 57個**（-19）
- 解放容量: 約 **155.7 MB**（キャッシュ含む）

### 2. VS Code 拡張の削除

| 拡張 | 理由 |
|------|------|
| `ms-vscode.powershell` | Homebrew から `powershell` を削除したため不要 |

- 拡張数: **37個 → 36個**

### 3. Java（OpenJDK 11）環境の修正

調査により以下の2つの問題を発見し修正した。

#### 問題 A: `JAVA_HOME` が未設定

- Maven / Gradle / Eclipse 等が JDK を見つけられない可能性があった
- **修正**: `~/.zshrc` に `export JAVA_HOME` を追加

```bash
export JAVA_HOME="/opt/homebrew/opt/openjdk@11/libexec/openjdk.jdk/Contents/Home"
```

#### 問題 B: システムJavaラッパー用シンボリックリンクがない

- `/Library/Java/JavaVirtualMachines/` が空で `/usr/libexec/java_home` が JDK を検出できなかった
- **修正**: シンボリックリンクを作成（ユーザーが `sudo` で実行）

```bash
sudo ln -sfn /opt/homebrew/opt/openjdk@11/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk-11.jdk
```

#### 修正後の確認結果

| チェック項目 | 結果 |
|-------------|------|
| `JAVA_HOME` | ✅ 設定済み |
| `/usr/libexec/java_home -V` | ✅ OpenJDK 11.0.30 を検出 |
| `java -version` | ✅ 11.0.30 |
| `javac -version` | ✅ 11.0.30 |

## 結果・成果物

### 変更したファイル

- `~/.zshrc` — `JAVA_HOME` の export を追加
- `/Library/Java/JavaVirtualMachines/openjdk-11.jdk` — シンボリックリンク作成
- [[現在の開発環境整理]] — formula 一覧・数、エディタ欄、VS Code 拡張数を更新

## 関連ノート

- [[現在の開発環境整理]]
- [[50.Reference/記録/2026-04-07 開発環境整理レポート|開発環境整理レポート]]
