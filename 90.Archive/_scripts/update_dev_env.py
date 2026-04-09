#!/usr/bin/env python3
"""
開発環境整理ノート 自動更新スクリプト
毎週月曜 9:00 (JST) に cron で実行
"""

import subprocess
import os
import re
from datetime import date
from pathlib import Path

# === 設定 ===
VAULT = Path.home() / "Documents" / "Obsidian_Strage"
OUTPUT = VAULT / "現在の開発環境整理.md"
ZSHRC = Path.home() / ".zshrc"

# cron 用に PATH を補完
EXTRA_PATHS = [
    "/opt/homebrew/bin",
    "/opt/homebrew/sbin",
    str(Path.home() / ".pyenv" / "bin"),
    str(Path.home() / ".pyenv" / "shims"),
    str(Path.home() / ".local" / "bin"),
    "/opt/homebrew/opt/openjdk@11/bin",
    "/usr/local/bin",
]
os.environ["PATH"] = ":".join(EXTRA_PATHS) + ":" + os.environ.get("PATH", "")


def run(cmd: str, fallback: str = "不明") -> str:
    """シェルコマンドを実行し、出力の1行目を返す"""
    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=15
        )
        out = r.stdout.strip() or r.stderr.strip()
        return out.split("\n")[0] if out else fallback
    except Exception:
        return fallback


def run_all(cmd: str) -> str:
    """シェルコマンドの全出力を返す"""
    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=30
        )
        return r.stdout.strip()
    except Exception:
        return ""


def extract_version(text: str, pattern: str = r"[\d]+\.[\d]+[\.\d]*") -> str:
    """テキストからバージョン番号を抽出"""
    m = re.search(pattern, text)
    return m.group(0) if m else text


# =====================================================
# データ収集
# =====================================================

today = date.today().isoformat()

# --- システム情報 ---
os_info_raw = run("uname -srm")  # e.g. "Darwin 25.3.0 arm64"
os_parts = os_info_raw.split()
os_info = f"macOS {os_parts[0]} {os_parts[1]} ({os_parts[2]})" if len(os_parts) >= 3 else os_info_raw
cpu_cores = run("sysctl -n hw.ncpu")
mem_bytes = run("sysctl -n hw.memsize")
try:
    mem_gb = int(mem_bytes) // (1024 ** 3)
except ValueError:
    mem_gb = "不明"

# --- CLI バージョン ---
python_system = extract_version(run("python3 --version"))
node_ver = extract_version(run("node --version"), r"[\d]+\.[\d]+[\.\d]*")
npm_ver = extract_version(run("npm --version"))
ruby_ver = extract_version(run("ruby --version"))
java_ver = extract_version(run("java --version"), r"[\d]+\.[\d]+[\.\d]*")
git_ver = extract_version(run("git --version"))
gh_ver = extract_version(run("gh --version"))
nvim_ver = extract_version(run("nvim --version"))
vim_ver = extract_version(run("vim --version | head -1"), r"[\d]+\.[\d]+")
brew_ver = extract_version(run("brew --version"))
ffmpeg_ver = extract_version(run("ffmpeg -version"))
make_ver = run("make --version | head -1")
curl_ver = extract_version(run("curl --version"))
jq_ver = extract_version(run("jq --version"), r"[\d]+\.[\d]+[\.\d]*")
claude_ver = extract_version(
    run("npm list -g @anthropic-ai/claude-code 2>/dev/null | grep claude-code || echo 不明"),
    r"[\d]+\.[\d]+[\.\d]*"
)
gemini_ver = extract_version(
    run("npm list -g @google/gemini-cli 2>/dev/null | grep gemini-cli || echo 不明"),
    r"[\d]+\.[\d]+[\.\d]*"
)
perl_ver = "標準"

# --- pyenv ---
pyenv_versions_raw = run_all("pyenv versions")
pyenv_python_versions = []
for line in pyenv_versions_raw.split("\n"):
    line = line.strip()
    if line and "anaconda" not in line.lower():
        ver = line.lstrip("* ").split()[0]
        if re.match(r"\d+\.\d+", ver):
            pyenv_python_versions.append(ver)

# conda 環境
conda_envs = run_all(
    "source $HOME/.pyenv/versions/anaconda3-*/etc/profile.d/conda.sh 2>/dev/null && conda env list 2>/dev/null"
)
conda_env_names = []
for line in conda_envs.split("\n"):
    line = line.strip()
    if line and not line.startswith("#") and "base" not in line.split()[0]:
        conda_env_names.append(line.split()[0])

# --- Homebrew ---
brew_formulas_raw = run_all("brew list --formula")
brew_formulas = sorted(brew_formulas_raw.split("\n")) if brew_formulas_raw else []
brew_formula_count = len(brew_formulas)

brew_casks_raw = run_all("brew list --cask")
brew_casks = sorted(brew_casks_raw.split("\n")) if brew_casks_raw else []
brew_cask_count = len(brew_casks)

# --- VS Code ---
vscode_exts_raw = run_all("code --list-extensions 2>/dev/null")
vscode_exts = sorted(vscode_exts_raw.split("\n")) if vscode_exts_raw else []
vscode_ext_count = len(vscode_exts)
vscode_ver = extract_version(run("code --version 2>/dev/null | head -1"))

# --- pip3 パッケージ ---
pip_pkgs_raw = run_all("pip3 list --format=freeze 2>/dev/null")
pip_pkgs = {}
for line in pip_pkgs_raw.split("\n"):
    if "==" in line:
        name, ver = line.split("==", 1)
        pip_pkgs[name.strip()] = ver.strip()

# --- PostgreSQL ---
pg_status = run("pg_isready -q && echo '稼働中' || echo '停止中'")
pg_port = run("pg_isready 2>/dev/null | grep -oE 'port [0-9]+' || echo 'port 5432'")
pg_port_num = re.search(r"\d+", pg_port)
pg_port_num = pg_port_num.group(0) if pg_port_num else "5432"

# --- .zshrc ---
try:
    zshrc_content = ZSHRC.read_text()
except Exception:
    zshrc_content = "（読み取りエラー）"

# PATH 構成解析
path_entries = []
for line in zshrc_content.split("\n"):
    if "export PATH=" in line and not line.strip().startswith("#"):
        path_entries.append(line.strip())

# 環境変数解析
env_vars = {}
for line in zshrc_content.split("\n"):
    m = re.match(r'^export\s+(\w+)=(.+)', line.strip())
    if m and m.group(1) != "PATH":
        env_vars[m.group(1)] = m.group(2).strip('"').strip("'")

# --- デスクトップアプリ検出 ---
apps_dir = Path("/Applications")
home_apps_dir = Path.home() / "Applications"


# =====================================================
# VS Code 拡張をカテゴリ分類
# =====================================================
def categorize_vscode_extensions(exts):
    categories = {
        "Python 系": [],
        "Java 系": [],
        "Docker": [],
        "Jupyter": [],
        "Git": [],
        "その他": [],
        "テーマ": [],
    }
    for ext in exts:
        ext_lower = ext.lower()
        name = ext.split(".")[-1]
        # テーマ判定を先に（github-plus-theme 等が git に誤分類されるのを防ぐ）
        if any(k in ext_lower for k in ["theme", "light", "dark", "matrix"]):
            categories["テーマ"].append(name)
        elif any(k in ext_lower for k in ["python", "pylance", "debugpy", "django", "jinja", "autodoc"]):
            categories["Python 系"].append(name)
        elif any(k in ext_lower for k in ["java", "maven", "gradle", "spring", "microprofile"]):
            categories["Java 系"].append(name)
        elif "docker" in ext_lower or "container" in ext_lower:
            categories["Docker"].append(name)
        elif "jupyter" in ext_lower:
            categories["Jupyter"].append(name)
        elif any(k in ext_lower for k in ["gitlens"]):
            categories["Git"].append(name)
        else:
            categories["その他"].append(name)
    return categories


vscode_cats = categorize_vscode_extensions(vscode_exts)


# =====================================================
# Markdown 生成
# =====================================================

# pyenv ツリー表示
pyenv_display = run_all("pyenv versions 2>/dev/null") or "（取得失敗）"
# アクティブバージョン判定
active_line = ""
for line in pyenv_display.split("\n"):
    if "*" in line:
        active_line = line.strip()
        break

# pyenv ブロック生成（メインエントリのみ表示、envs サブパスは除外）
pyenv_block_lines = []
anaconda_shown = False
for line in pyenv_display.split("\n"):
    line_s = line.strip()
    if not line_s:
        continue
    ver = line_s.replace("*", "").strip().split()[0]
    # anaconda の envs サブパス (anaconda3-.../envs/xxx) はスキップ
    if "/envs/" in ver:
        continue
    if "*" in line_s:
        pyenv_block_lines.append(f"* {ver:<20}← 現在アクティブ")
    elif "anaconda" in ver.lower() and not anaconda_shown:
        anaconda_shown = True
        pyenv_block_lines.append(f"  {ver}")
        for i, env_name in enumerate(conda_env_names):
            connector = "└──" if i == len(conda_env_names) - 1 else "├──"
            pyenv_block_lines.append(f"    {connector} {env_name}")
    elif re.match(r"\d", ver):
        pyenv_block_lines.append(f"  {ver:<20}← 手動インストール版")

pyenv_block = "\n".join(pyenv_block_lines)

# pip パッケージ表示
pip_display = ", ".join(f"{k} {v}" for k, v in sorted(pip_pkgs.items()))
if not pip_display:
    pip_display = "（パッケージなし）"

# .zshrc PATH 構成テーブル
path_table_rows = []
path_order = [
    ("$PYENV_ROOT/bin", "pyenv 本体"),
    ("$HOME/.local/bin", "Poetry"),
    ("/opt/homebrew/opt/openjdk@11/bin", "Java 11"),
    ("標準PATH", "システムデフォルト"),
]
for i, (p, desc) in enumerate(path_order, 1):
    path_table_rows.append(f"| {i} | `{p}` | {desc} |")
path_table = "\n".join(path_table_rows)

# 環境変数テーブル
env_table_rows = []
for k, v in env_vars.items():
    # 長い値は短縮
    display_v = v if len(v) < 50 else v[:47] + "..."
    desc = ""
    if "PYENV" in k:
        desc = "pyenv ルート"
    elif "JAVA" in k:
        desc = "Java ホーム"
    env_table_rows.append(f"| `{k}` | `{display_v}` | {desc} |")
env_var_table = "\n".join(env_table_rows)


# =====================================================
# 最終 Markdown 出力
# =====================================================

markdown = f"""# 開発環境 - 現状報告書

**調査日**: {today}
**OS**: {os_info}
**CPU**: Apple Silicon {cpu_cores}コア
**メモリ**: {mem_gb} GB

---

## デスクトップアプリケーション

### 開発・IDE

| アプリ | 用途 |
|-------|------|
| PyCharm CE | Python IDE |
| VS Code {vscode_ver} | 汎用エディタ（拡張{vscode_ext_count}個） |
| Eclipse 2025-03 | Java IDE |
| GitHub Desktop | Git GUI クライアント |
| iTerm / iTermAI | ターミナルエミュレータ |
| DBeaver | データベース管理GUI |
| pgAdmin 4 | PostgreSQL 管理GUI |

### ブラウザ

| アプリ | 用途 |
|-------|------|
| Brave Browser | ブラウザ |
| Google Chrome | ブラウザ |
| Safari | 標準ブラウザ |

### 生産性・ノート

| アプリ | 用途 |
|-------|------|
| Obsidian | ナレッジベース |
| Notion / Notion Web Clipper | ドキュメント・クリッピング |
| Evernote | ノート |
| Goodnotes | 手書きノート |
| Numbers / Pages | Apple オフィス系 |

### メディア・音楽

| アプリ | 用途 |
|-------|------|
| Finale | 楽譜作成 |
| ARIA Player | Finale用音源再生 |
| Garritan Instruments for Finale | 楽器音源ライブラリ |
| Audacity | 音声編集 |
| VLC | メディアプレイヤー |
| Spotify | 音楽ストリーミング |
| IMSLP | 楽譜ライブラリ |
| iMovie | 動画編集 |

### コミュニケーション

| アプリ | 用途 |
|-------|------|
| Discord | チャット |
| LINE | メッセージ |

### ユーティリティ

| アプリ | 用途 |
|-------|------|
| Claude | AI アシスタント |
| TradingView | 投資チャート |
| Kindle | 電子書籍 |
| Prime Video | 動画 |
| AppCleaner | アプリ削除 |
| Clipy | クリップボード管理 |
| KeyClu | ショートカット表示 |
| Free Download Manager | ダウンロード |
| The Unarchiver | 解凍 |
| HHKB Keymap Tool | キーボード設定 |
| Logi Options+ | Logitechデバイス設定 |
| Countdown Timer Plus / Smart Countdown Timer | タイマー |

### ゲーム

Minecraft, Factorio, Divinity: Original Sin 2, Sim City 4, World of Guns, Snes9x

---

## CLI ツール

### 言語・ランタイム

| ツール | バージョン | 備考 |
|-------|-----------|------|
| Python | {python_system} | Apple 標準（system） |{(''.join(chr(10) + f"| Python | {v} | pyenv 管理 |" for v in pyenv_python_versions)) if pyenv_python_versions else ''}
| Anaconda | 2024.10-1 | pyenv 管理。conda環境: {", ".join(conda_env_names) if conda_env_names else "なし"} |
| Node.js | v{node_ver} | |
| npm | {npm_ver} | |
| Ruby | {ruby_ver} | Apple 標準 |
| OpenJDK | {java_ver} | Homebrew。`.zshrc` でPATH設定済み |
| Perl | {perl_ver} | |

### エディタ（CLI）

| ツール | バージョン |
|-------|-----------|
| Neovim | {nvim_ver} |
| Vim | {vim_ver} |

### パッケージマネージャー

| ツール | バージョン | 備考 |
|-------|-----------|------|
| Homebrew | {brew_ver} | formula {brew_formula_count}個, cask {brew_cask_count}個 |
| pyenv | インストール済み | Python バージョン管理 |
| pip3 | {extract_version(run("pip3 --version"))} | |
| npm | {npm_ver} | |
| gem | {extract_version(run("gem --version"))} | |

### データベース

| ツール | ステータス |
|-------|-----------|
| PostgreSQL 15 | {pg_status}（port {pg_port_num}） |

### バージョン管理

| ツール | バージョン |
|-------|-----------|
| Git | {git_ver} |
| GitHub CLI (gh) | {gh_ver} |
| SSH鍵 | ed25519（設定済み） |

### メディア処理

| ツール | バージョン |
|-------|-----------|
| ffmpeg | {ffmpeg_ver} |

### ビルドツール

| ツール | バージョン |
|-------|-----------|
| Make | {make_ver} |

### その他 CLI

| ツール | 用途 |
|-------|------|
| curl {curl_ver} | HTTP通信 |
| jq {jq_ver} | JSON処理 |
| coreutils | GNU コマンド群 |
| grep, sed, awk | テキスト処理（BSD標準） |

### AI ツール（グローバル npm）

| ツール | バージョン |
|-------|-----------|
| Claude Code | {claude_ver} |
| Gemini CLI | {gemini_ver} |

---

## VS Code 拡張機能（{vscode_ext_count}個）

### Python 系

{", ".join(vscode_cats["Python 系"]) if vscode_cats["Python 系"] else "（なし）"}

### Java 系

{", ".join(vscode_cats["Java 系"]) if vscode_cats["Java 系"] else "（なし）"}

### Docker

{", ".join(vscode_cats["Docker"]) if vscode_cats["Docker"] else "（なし）"}

### Jupyter

{", ".join(vscode_cats["Jupyter"]) if vscode_cats["Jupyter"] else "（なし）"}

### Git

{", ".join(vscode_cats["Git"]) if vscode_cats["Git"] else "（なし）"}

### その他

{", ".join(vscode_cats["その他"]) if vscode_cats["その他"] else "（なし）"}

### テーマ

{", ".join(vscode_cats["テーマ"]) if vscode_cats["テーマ"] else "（なし）"}

---

## pyenv / Anaconda 環境

```
{pyenv_block}
```

---

## Python パッケージ（system pip3）

{pip_display}

---

## Homebrew formula（{brew_formula_count}個）

{", ".join(brew_formulas)}

## Homebrew cask（{brew_cask_count}個）

{", ".join(brew_casks)}

---

## シェル環境

| 項目 | 値 |
|------|-----|
| シェル | /bin/zsh |
| ホーム | /Users/fukudakeishi |
| .zshrc | あり |
| .bash_profile | 削除済み（不要だったため） |
| SSH鍵 | ~/.ssh/id_ed25519.pub |

### .zshrc 設定内容

```zsh
{zshrc_content}
```

**PATH 構成まとめ（優先順位順）:**

| 順序 | PATH | 用途 |
|------|------|------|
{path_table}

**環境変数:**

| 変数 | 値 | 用途 |
|------|-----|------|
{env_var_table}

**プロンプト:** `ディレクトリ名 gitブランチ %` 形式（開発向けカスタム）

---

## 未インストール（主要なもの）

Docker, Docker Compose, Go, Rust/Cargo, yarn, pnpm, cmake, pytest, jest, wget
"""

# ファイル書き出し
OUTPUT.write_text(markdown.strip() + "\n")
print(f"✅ 更新完了: {today}")
print(f"   出力: {OUTPUT}")
