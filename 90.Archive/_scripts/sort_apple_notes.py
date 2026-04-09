#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Apple Notes Content Sorter
読み込まれたメモをカテゴリ別に仕分けるスクリプト
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import re

VAULT_ROOT = Path("/Users/fukudakeishi/Documents/Obsidian_Strage")
APPLE_NOTES = VAULT_ROOT / "Apple Notes"
LOG_FILE = VAULT_ROOT / "90.Archive/_scripts/sort_apple_notes_log.txt"

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def categorize_file(file_path: Path) -> str:
    """ファイルをカテゴリに分類"""
    name = file_path.name

    # AI対話録（読み込まれたメモ 1-3のファイル）
    if any(folder in name for folder in ["読み込まれたメモ 1", "読み込まれたメモ 2", "読み込まれたメモ 3"]):
        return "20.Ideas/思想・対話"

    # メール下書き
    if "メール" in name or "Mail" in name or "draft" in name.lower():
        return "50.Reference/メール"

    # 人名（単語が短い、敬称がある）
    if re.match(r'^[ぁ-ん].*?(さん|君|氏|先生).*?\.md$', name) or \
       re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+\.md$', name):
        return "40.People"

    # 音楽関連キーワード
    if any(kw in name for kw in ["音楽", "演奏", "Concert", "Recording", "曲", "楽"]):
        return "30.Music/演奏活動"

    # 思想断片・短いタイトル（3単語未満）
    word_count = len(name.replace(".md", "").split())
    if word_count <= 3:
        return "20.Ideas/思想断片"

    # デフォルト: 記録フォルダ
    return "50.Reference/記録"

def sort_apple_notes(dry_run=False):
    """Apple Notesを仕分け"""
    log(f"Apple Notes Sorter 開始 (mode={'DRY-RUN' if dry_run else 'EXECUTE'})")

    moves = []

    # Apple Notes直下のファイルをスキャン
    for item in APPLE_NOTES.iterdir():
        if item.is_file() and item.suffix == ".md":
            category = categorize_file(item)
            dest_folder = VAULT_ROOT / category
            dest_file = dest_folder / item.name

            # サブフォルダ内のファイル（読み込まれたメモ配下）
            if "読み込まれたメモ" in str(item):
                continue  # これはサブフォルダ内なので個別処理

            moves.append({
                "source": item,
                "dest_folder": dest_folder,
                "dest_file": dest_file,
                "category": category,
            })

    # 読み込まれたメモサブフォルダの処理
    memo_folders = [
        APPLE_NOTES / "読み込まれたメモ",
        APPLE_NOTES / "読み込まれたメモ 1",
        APPLE_NOTES / "読み込まれたメモ 2",
        APPLE_NOTES / "読み込まれたメモ 3",
    ]

    for memo_folder in memo_folders:
        if memo_folder.exists():
            for item in memo_folder.rglob("*.md"):
                dest_folder = VAULT_ROOT / "20.Ideas/思想・対話"
                dest_file = dest_folder / item.name

                # 既存ファイルとの競合を避けるため、フォルダ名をプレフィックスに
                if dest_file.exists() and item != dest_file:
                    prefix = memo_folder.name.replace("読み込まれたメモ", "memo").strip()
                    if prefix:
                        dest_file = dest_folder / f"[{prefix}] {item.name}"

                moves.append({
                    "source": item,
                    "dest_folder": dest_folder,
                    "dest_file": dest_file,
                    "category": "20.Ideas/思想・対話",
                })

    log(f"分類対象: {len(moves)}ファイル")

    # 移動実行
    success_count = 0
    for move in moves:
        src = move["source"]
        dst_folder = move["dest_folder"]
        dst_file = move["dest_file"]

        if not src.exists():
            log(f"❌ 見つかりません: {src}")
            continue

        if not dry_run:
            dst_folder.mkdir(parents=True, exist_ok=True)

            # コンフリクト確認
            if dst_file.exists() and src != dst_file:
                log(f"⚠️  既に存在: {dst_file.name} (スキップ)")
                continue

            try:
                shutil.move(str(src), str(dst_file))
                log(f"✓ {src.name} → {move['category']}")
                success_count += 1
            except Exception as e:
                log(f"❌ エラー: {src.name} - {str(e)}")
        else:
            log(f"→ {src.name} → {move['category']}")
            success_count += 1

    log(f"完了: {success_count}ファイル処理")

if __name__ == "__main__":
    import sys
    dry_run = len(sys.argv) > 1 and sys.argv[1] == "--dry-run"
    sort_apple_notes(dry_run=dry_run)
