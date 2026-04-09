#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Dashboard Auto-Updater
Home.md の統計情報を自動更新するスクリプト
毎日実行される想定
"""

import os
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

VAULT_ROOT = Path("/Users/fukudakeishi/Documents/Obsidian_Strage")
HOME_MD = VAULT_ROOT / "00.Home/Home.md"
IDEAS_FOLDER = VAULT_ROOT / "20.Ideas"
MUSIC_FOLDER = VAULT_ROOT / "30.Music"
PEOPLE_FOLDER = VAULT_ROOT / "40.People"
REFERENCE_FOLDER = VAULT_ROOT / "50.Reference"

def count_files_by_category():
    """カテゴリ別ファイル数をカウント"""
    counts = defaultdict(int)

    for file_path in IDEAS_FOLDER.rglob("*.md"):
        # フロントマターからcategoryを抽出
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                match = re.search(r'category:\s*"([^"]+)"', content)
                if match:
                    category = match.group(1)
                    counts[category] += 1
                else:
                    counts["未分類"] += 1
        except Exception as e:
            print(f"⚠️  エラー: {file_path} - {e}")

    return counts

def count_files_by_status():
    """ステータス別ファイル数をカウント"""
    status_counts = defaultdict(int)

    for file_path in IDEAS_FOLDER.rglob("*.md"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                match = re.search(r'status:\s*(\w+)', content)
                if match:
                    status = match.group(1)
                    status_counts[status] += 1
        except Exception as e:
            pass

    return status_counts

def get_folder_stats():
    """各フォルダの統計情報を取得"""
    stats = {}

    # 20.Ideas
    ideas_count = len(list(IDEAS_FOLDER.rglob("*.md")))
    stats["20.Ideas"] = ideas_count

    # 30.Music
    music_count = len(list(MUSIC_FOLDER.rglob("*.md")))
    stats["30.Music"] = music_count

    # 40.People
    people_count = len(list(PEOPLE_FOLDER.rglob("*.md")))
    stats["40.People"] = people_count

    # 50.Reference
    ref_count = len(list(REFERENCE_FOLDER.rglob("*.md")))
    stats["50.Reference"] = ref_count

    return stats

def generate_statistics_section():
    """統計セクションを生成"""
    stats = get_folder_stats()
    category_counts = count_files_by_category()
    status_counts = count_files_by_status()

    # 統計テーブル
    lines = []
    lines.append("## 📊 Vault Statistics")
    lines.append("")
    lines.append("### ファイル数（フォルダ別）")
    lines.append("")
    lines.append("| フォルダ | ファイル数 |")
    lines.append("|---------|----------|")

    total = 0
    for folder, count in sorted(stats.items()):
        lines.append(f"| {folder} | {count} |")
        total += count

    lines.append(f"| **合計** | **{total}** |")
    lines.append("")

    # カテゴリ別
    lines.append("### カテゴリ別（20.Ideas 内）")
    lines.append("")
    lines.append("| カテゴリ | ファイル数 |")
    lines.append("|---------|----------|")

    for category in sorted(category_counts.keys()):
        count = category_counts[category]
        lines.append(f"| {category} | {count} |")

    lines.append("")

    # ステータス別
    lines.append("### ステータス別")
    lines.append("")
    lines.append("| ステータス | ファイル数 |")
    lines.append("|-----------|----------|")

    for status in ["進行中", "検討中", "未検討", "完了", "廃棄"]:
        if status in status_counts:
            count = status_counts[status]
            lines.append(f"| {status} | {count} |")

    lines.append("")

    return "\n".join(lines)

def update_home_md():
    """Home.md を更新"""
    try:
        with open(HOME_MD, "r", encoding="utf-8") as f:
            content = f.read()

        # 統計セクションを特定（マーカーを使用）
        # マーカー: <!-- STATISTICS_START --> ... <!-- STATISTICS_END -->

        stats_section = generate_statistics_section()

        # セクション置換
        pattern = r'## 📊 Vault Statistics\n.*?(?=\n## |\Z)'
        new_content = re.sub(
            pattern,
            stats_section.rstrip(),
            content,
            flags=re.DOTALL
        )

        # 最終更新日時を更新
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_content = re.sub(
            r'Last Updated.*',
            f'Last Updated: {timestamp}',
            new_content
        )

        # ファイルに書き込み
        with open(HOME_MD, "w", encoding="utf-8") as f:
            f.write(new_content)

        print(f"✅ Home.md を更新しました ({timestamp})")
        return True

    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == "__main__":
    success = update_home_md()
    exit(0 if success else 1)
