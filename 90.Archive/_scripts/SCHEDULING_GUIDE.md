# 🕐 Obsidian Vault 自動化スケジューリング ガイド

**作成日**: 2026-04-06  
**目的**: Home.md ダッシュボード、Apple Notes の定期自動更新

---

## 📋 概要

このドキュメントは、Vault の自動更新タスクをスケジュール実行する3つの方法を説明します。

---

## 🔧 実装済みのスクリプト

### 1. `update_dashboard.py`
**目的**: Home.md の統計情報を自動更新  
**実行内容**:
- 20.Ideas/ の総ファイル数
- カテゴリ別ファイル数
- ステータス別ファイル数
- 最終更新時刻

**実行例**:
```bash
python3 update_dashboard.py
# 出力: ✅ Home.md を更新しました (2026-04-06 23:11)
```

### 2. `sort_apple_notes.py`
**目的**: Apple Notes フォルダのコンテンツを再仕分け  
**実行例**:
```bash
python3 sort_apple_notes.py  # ドライラン（デフォルト）
```

### 3. `add_frontmatter.py`
**目的**: フロントマターなしのファイルに YAML を付与  
**実行例**:
```bash
python3 add_frontmatter.py --execute
```

---

## ⏰ スケジューリング方法

### **方法 1️⃣: macOS/Linux Cron（推奨・永続的）**

#### セットアップ

```bash
# crontab を編集
crontab -e
```

#### サンプル設定

```bash
# 毎日午前9時にダッシュボード更新
0 9 * * * /usr/bin/python3 /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/update_dashboard.py >> /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/dashboard_update.log 2>&1

# 毎週月曜の朝8時に Apple Notes を仕分け
0 8 * * 1 /usr/bin/python3 /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/sort_apple_notes.py >> /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/sort_apple_notes_log.txt 2>&1

# 毎月1日の午前5時にフロントマターを追加
0 5 1 * * /usr/bin/python3 /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/add_frontmatter.py --execute
```

#### Cron 記法リファレンス

```
分  時  日  月  曜日  コマンド
0   9   *   *   *     → 毎日午前9時
0   9   *   *   1-5   → 平日午前9時
0   */6 *   *   *     → 6時間ごと
*/30 * *   *   *     → 30分ごと
0   0   1   *   *     → 毎月1日
```

#### 動作確認

```bash
# crontab リスト表示
crontab -l

# ログファイル確認
tail -f /Users/fukudakeishi/Documents/Obsidian_Strage/90.Archive/_scripts/dashboard_update.log
```

#### 削除

```bash
crontab -r
```

---

### **方法 2️⃣: Claude Code（セッションベース）**

Claude Code 内で CronCreate を使用します。

```python
# 例：毎日午前9時
CronCreate(
    cron="0 9 * * *",
    prompt="Obsidian Vault ダッシュボード更新スクリプトを実行",
    recurring=True
)
```

**特徴**:
- ✅ セットアップが簡単
- ✅ Claude Code で管理できる
- ❌ セッション終了時に消える
- ❌ 7日で期限切れ（自動削除）

**用途**: 開発中のテスト実行、短期的なスケジュール

---

### **方法 3️⃣: GitHub Actions（クラウド）**

#### セットアップ（Vault を Git リポジトリとする場合）

`.github/workflows/vault-update.yml`:
```yaml
name: Vault Dashboard Update

on:
  schedule:
    # 毎日UTC 9:00 (JST 18:00) に実行
    - cron: '0 9 * * *'

jobs:
  update:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Run dashboard update
        run: python3 90.Archive/_scripts/update_dashboard.py
      
      - name: Commit and push
        run: |
          git config user.name "Vault Bot"
          git config user.email "vault@example.com"
          git add 00.Home/Home.md
          git commit -m "chore: auto-update vault dashboard" || true
          git push
```

**特徴**:
- ✅ クラウドで実行（マシン不要）
- ✅ Git と統合
- ❌ リポジトリが必要
- ❌ セットアップが複雑

**用途**: チーム Vault、GitHub で管理する場合

---

## 📊 比較表

| 項目 | Cron | Claude Code | GitHub Actions |
|------|------|-----------|---------|
| **セットアップ難度** | 中 | 簡単 | 難 |
| **永続性** | ✅ 永続 | ❌ 一時的 | ✅ 永続 |
| **マシン依存** | 現マシン | Claude | クラウド |
| **コスト** | 無料 | 無料 | 無料 |
| **推奨用途** | **本番運用** | **テスト** | **チーム運用** |

---

## 🚀 運用例

### 例1: 個人利用（推奨）

```bash
# Cron で毎日午前9時に自動更新
0 9 * * * /usr/bin/python3 .../update_dashboard.py
```

### 例2: 開発時のテスト

```bash
# Claude Code で手動トリガー
python3 update_dashboard.py
```

### 例3: チーム運用

```yaml
# GitHub Actions で自動更新・自動コミット
schedule:
  - cron: '0 9 * * *'
```

---

## 🔍 トラブルシューティング

### Q: Cron ジョブが実行されない
**A**: 以下を確認してください

```bash
# 1. crontab が登録されているか
crontab -l

# 2. Python パスが正しいか
which python3

# 3. ログをチェック
tail -100 dashboard_update.log

# 4. システムログ確認（macOS）
log stream --predicate 'eventMessage contains[cd] "cron"'
```

### Q: ログが記録されない
**A**: ログディレクトリの権限を確認

```bash
chmod 755 90.Archive/_scripts/
touch 90.Archive/_scripts/dashboard_update.log
chmod 666 90.Archive/_scripts/dashboard_update.log
```

### Q: Home.md が更新されない
**A**: スクリプト内の正規表現パターンを確認

```bash
# Home.md の構造が変わった場合は
# update_dashboard.py の正規表現を修正してください
python3 update_dashboard.py  # テスト実行
```

---

## 📝 カスタマイズ

### スケジュール変更

```bash
# 毎日午後3時に変更
0 15 * * * /usr/bin/python3 ...

# 毎週金曜午前10時
0 10 * * 5 /usr/bin/python3 ...

# 毎月15日午前9時
0 9 15 * * /usr/bin/python3 ...
```

### ログ出力の詳細化

```bash
# 現在
>> dashboard_update.log 2>&1

# より詳細
>> dashboard_update.log 2>&1
# または
2>&1 | tee -a dashboard_update.log
```

### 複数スクリプトを連続実行

```bash
# 3つを順番に実行
0 9 * * * /usr/bin/python3 .../update_dashboard.py && /usr/bin/python3 .../sort_apple_notes.py && /usr/bin/python3 .../add_frontmatter.py
```

---

## ✅ チェックリスト

- [ ] Cron 登録完了: `crontab -l` で確認
- [ ] ログファイル作成: `dashboard_update.log` 存在確認
- [ ] テスト実行: `python3 update_dashboard.py` 動作確認
- [ ] Home.md 更新確認: 統計情報が自動更新されている
- [ ] Obsidian で確認: ダッシュボードの表示更新

---

## 📞 サポート

問題が発生した場合：

1. ログを確認: `tail -f dashboard_update.log`
2. スクリプトをテスト実行: `python3 update_dashboard.py`
3. Cron 構文を検証: [crontab.guru](https://crontab.guru)

---

**Last Updated**: 2026-04-06  
**Status**: ✅ Ready for production
