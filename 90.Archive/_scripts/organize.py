#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Obsidian Vault Organizer
自動ファイル仕分けスクリプト
- --dry-run: 実行予定内容のシミュレーション
- --execute: 実際に実行
"""

import os
import sys
import shutil
from pathlib import Path
from datetime import datetime
import json

# ========== 設定 ==========
VAULT_ROOT = Path("/Users/fukudakeishi/Documents/Obsidian_Strage")
LOG_FILE = VAULT_ROOT / "90.Archive/_scripts/organize_log.txt"

# フォルダマッピング
RULES = {
    "music_scores_asset": {
        "pattern": lambda p: p.parent.name == "score" and p.suffix.lower() == ".pdf",
        "destination": "30.Music/楽譜",
    },
    "music_audio_asset": {
        "pattern": lambda p: p.parent.name == "音声" and p.suffix.lower() in [".m4a", ".mp3", ".wav", ".aiff"],
        "destination": "30.Music/音源",
    },
    "assets_pdf": {
        "pattern": lambda p: p.parent.name == "PDF=pictur" and p.suffix.lower() == ".pdf",
        "destination": "60.Assets",
    },
    "assets_image": {
        "pattern": lambda p: p.parent.name == "PDF=pictur" and p.suffix.lower() in [".jpg", ".jpeg", ".png", ".gif", ".webp"],
        "destination": "60.Assets",
    },
    "terminal_logs": {
        "pattern": lambda p: p.name.startswith("Last login"),
        "destination": "90.Archive/tech-logs",
    },
    "cleanup_error_files": {
        "pattern": lambda p: p.name in [",.md", "kむcんhんっ〜.md", "ようこそ.md"],
        "destination": "90.Archive/cleanup",
    },
}

# 対応ファイルマッピング（アセットに対応するMDファイル）
MD_MAPS = {
    "Stravinsky - Firebird Suite 1911 (Violins).pdf": "30.Music/楽譜",
    "Complete Score - Für Elise, WoO 59 (Beethoven).md": "30.Music/楽譜",
    "sussmayr_vn.pdf": "30.Music/楽譜",
    "通話録音.md": "30.Music/音源",
    "榎本圭さんとの通話.md": "30.Music/音源",
    "河島楽器さんとの通話.md": "30.Music/音源",
    "T&K Co., Ltd..md": "60.Assets",
    "8253.md": "60.Assets",
    "Image.pdf.md": "60.Assets",
    "2QzX56jcHzBwjLZ.md": "60.Assets",
    "アナリーゼのやり方（上巻）.md": "30.Music/楽譜",
}

# ========== ログ出力 ==========
def log(msg: str, dry_run: bool = False):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prefix = "[DRY-RUN]" if dry_run else "[EXEC]"
    line = f"{prefix} {timestamp} {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

# ========== ファイル検索と分類 ==========
def find_files_to_move(dry_run=False):
    """ルール対象ファイルを見つける"""
    moves = []

    # Vault内全ファイルをスキャン
    for root, dirs, files in os.walk(VAULT_ROOT):
        # 除外フォルダ
        dirs[:] = [d for d in dirs if not d.startswith(".")]

        for file in files:
            file_path = Path(root) / file
            rel_path = file_path.relative_to(VAULT_ROOT)

            # 既存フォルダ（00, 10, ... 80）のファイルはスキップ
            if any(rel_path.parts[0].startswith(prefix) for prefix in ["00", "10", "20", "30", "40", "50", "60", "80"]):
                continue

            # ルールマッチング
            for rule_name, rule in RULES.items():
                if rule["pattern"](file_path):
                    dest = VAULT_ROOT / rule["destination"]
                    moves.append({
                        "source": file_path,
                        "dest_folder": dest,
                        "dest_file": dest / file,
                        "rule": rule_name,
                    })
                    break

    # 対応MDファイルをマッピング
    for md_name, dest_folder in MD_MAPS.items():
        md_path = VAULT_ROOT / "Apple Notes" / md_name
        if md_path.exists():
            moves.append({
                "source": md_path,
                "dest_folder": VAULT_ROOT / dest_folder,
                "dest_file": VAULT_ROOT / dest_folder / md_name,
                "rule": "mapped_md",
            })

    return moves

# ========== 実行 ==========
def execute_moves(moves: list, dry_run=True):
    """ファイル移動を実行"""
    success_count = 0
    error_count = 0

    log(f"処理開始: {len(moves)}ファイル", dry_run)

    for move in moves:
        src = move["source"]
        dst_folder = move["dest_folder"]
        dst_file = move["dest_file"]

        if not src.exists():
            log(f"❌ 見つかりません: {src.relative_to(VAULT_ROOT)}", dry_run)
            error_count += 1
            continue

        # 宛先フォルダ作成
        if not dry_run:
            dst_folder.mkdir(parents=True, exist_ok=True)

        # コンフリクト確認
        if dst_file.exists() and src != dst_file:
            log(f"⚠️  既に存在: {dst_file.relative_to(VAULT_ROOT)} (スキップ)", dry_run)
            error_count += 1
            continue

        # 移動実行
        if dry_run:
            log(f"→ {src.relative_to(VAULT_ROOT)} → {dst_file.relative_to(VAULT_ROOT)}", dry_run)
        else:
            try:
                shutil.move(str(src), str(dst_file))
                log(f"✓ 移動完了: {src.relative_to(VAULT_ROOT)} → {dst_file.relative_to(VAULT_ROOT)}", dry_run)
                success_count += 1
            except Exception as e:
                log(f"❌ エラー: {src.relative_to(VAULT_ROOT)} - {str(e)}", dry_run)
                error_count += 1

    log(f"完了: 成功 {success_count}, エラー {error_count}", dry_run)
    return success_count, error_count

# ========== メイン ==========
def main():
    if len(sys.argv) < 2:
        print("使用方法: python organize.py [--dry-run|--execute]")
        sys.exit(1)

    mode = sys.argv[1]
    dry_run = (mode == "--dry-run")

    if mode not in ["--dry-run", "--execute"]:
        print("エラー: --dry-run または --execute を指定してください")
        sys.exit(1)

    # ログファイル初期化（実行時のみ）
    if not dry_run:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*60}\n")

    log(f"Obsidian Vault Organizer 開始 (mode={mode})", dry_run)
    moves = find_files_to_move(dry_run)
    success, errors = execute_moves(moves, dry_run)
    log(f"処理完了: 成功 {success}, エラー {errors}", dry_run)

if __name__ == "__main__":
    main()
