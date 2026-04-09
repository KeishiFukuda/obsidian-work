#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Add Frontmatter to Notes
既存フロントマターがないファイルに標準フロントマターを追加
"""

import os
import re
from pathlib import Path
from datetime import datetime

VAULT_ROOT = Path("/Users/fukudakeishi/Documents/Obsidian_Strage")

# カテゴリマッピング
CATEGORY_MAPPING = {
    "20.Ideas/思想・対話": "思想",
    "20.Ideas/思想断片": "思想",
    "20.Ideas/行動指針": "思想",
    "30.Music/演奏活動": "音楽",
    "30.Music/楽譜": "音楽",
    "30.Music/音源": "音楽",
    "40.People": "人間関係",
    "50.Reference/メール": "日常",
    "50.Reference/記録": "日常",
    "50.Reference/ブックマーク": "技術",
}

FRONTMATTER_TEMPLATE = """---
title: "{title}"
created: {created_date}
modified: {modified_date}
status: 未検討
category: "{category}"
tags: []
source: "Apple Notes"
related: []
---
"""

def get_file_category(file_path: Path) -> str:
    """ファイルパスからカテゴリを決定"""
    for key, value in CATEGORY_MAPPING.items():
        if key in str(file_path):
            return value
    return "日常"

def has_frontmatter(content: str) -> bool:
    """フロントマターが存在するか判定"""
    return content.startswith("---")

def add_frontmatter_to_file(file_path: Path, dry_run=False):
    """ファイルにフロントマターを追加"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 既にフロントマターがあればスキップ
        if has_frontmatter(content):
            return None

        # ファイル情報から日付を取得
        stat = file_path.stat()
        created_date = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d")
        modified_date = created_date

        # タイトル（ファイル名から.mdを除いたもの）
        title = file_path.stem.replace("_", " ")

        # カテゴリ
        category = get_file_category(file_path)

        # フロントマター生成
        frontmatter = FRONTMATTER_TEMPLATE.format(
            title=title,
            created_date=created_date,
            modified_date=modified_date,
            category=category,
        )

        # 新しいコンテンツ
        new_content = frontmatter + content

        if not dry_run:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(new_content)

        return {
            "file": str(file_path.relative_to(VAULT_ROOT)),
            "status": "added",
            "category": category,
        }

    except Exception as e:
        return {
            "file": str(file_path.relative_to(VAULT_ROOT)),
            "status": "error",
            "error": str(e),
        }

def process_folders(dry_run=True):
    """対象フォルダのファイルを処理"""
    targets = [
        "20.Ideas",
        "30.Music/演奏活動",
        "40.People",
        "50.Reference",
    ]

    results = []
    for target in targets:
        target_path = VAULT_ROOT / target
        if target_path.exists():
            for file_path in target_path.rglob("*.md"):
                result = add_frontmatter_to_file(file_path, dry_run=dry_run)
                if result:
                    results.append(result)

    return results

def print_results(results, dry_run):
    """結果を出力"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prefix = "[DRY-RUN]" if dry_run else "[EXECUTE]"

    print(f"\n{prefix} {timestamp} Frontmatter Processor")
    print(f"処理: {len(results)}ファイル\n")

    success = [r for r in results if r["status"] == "added"]
    errors = [r for r in results if r["status"] == "error"]

    for r in success:
        print(f"✓ {r['file']} (category: {r['category']})")

    if errors:
        print(f"\n❌ エラー: {len(errors)}ファイル")
        for r in errors:
            print(f"  - {r['file']}: {r['error']}")

    print(f"\n完了: 成功 {len(success)}, エラー {len(errors)}")

if __name__ == "__main__":
    import sys
    dry_run = len(sys.argv) <= 1 or sys.argv[1] != "--execute"

    results = process_folders(dry_run=dry_run)
    print_results(results, dry_run)
