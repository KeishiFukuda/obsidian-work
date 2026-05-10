---
title: 家計簿アプリ 設計メモ
created: 2026-05-10
tags: [python, postgresql, project, budget-app]
---

# 家計簿アプリ 設計メモ

## 1. 目的・コンセプト

日々のお金の動きを記録し、**過去のデータから今後の支出を計画する**ためのアプリ。

## 2. 要件サマリー

| 項目      | 内容                                                                        |
| ------- | ------------------------------------------------------------------------- |
| 入力タイミング | 毎日就寝前に1回                                                                  |
| 入力ソース   | レシート・通帳からの手入力                                                             |
| 入力形式    | ターミナル対話式（GUIなし）                                                           |
| データ保存先  | PostgreSQL（`practice_db`）                                                 |
| 自動化     | 後回し（将来：レシート画像認識）                                                          |
| 実行環境    | macOS 26 / Python 3.12（uv管理・専用venv予定） / PostgreSQL 15（Homebrew） / PyCharm |

## 3. 設計方針

| 方針                   | 理由                      |
| -------------------- | ----------------------- |
| 1取引 = 1レコード          | 後で「何にいくら使ったか」を集計可能にするため |
| 派生値（合計・残高・前日比）は保存しない | 不整合防止。SQLクエリで都度計算する     |
| 口座は別テーブル化            | 将来クレジットカード追加時に拡張可能にするため |
| カテゴリ分類あり             | 計画立案のために支出内訳が必要         |
| 収入も記録                | 給料・講師料など定期収入も収支に含める     |

## 4. テーブル一覧

| テーブル名 | 役割 |
|-----------|------|
| `accounts` | 口座マスタ（現金・預金、将来クレジット） |
| `categories` | カテゴリマスタ（食費・交通費・給料など） |
| `transactions` | 取引明細（日々の収入・支出） |
| `initial_balances` | アプリ開始時点の初期残高 |
| `transfers` | 口座間振替（ATM出金など） |

## 5. スキーマ詳細

### 5.1 accounts（口座マスタ）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| code | VARCHAR(20) | PRIMARY KEY | 口座コード（例: 'cash', 'bank'） |
| name | VARCHAR(50) | NOT NULL | 表示名（例: '現金', '預金'） |
| account_type | VARCHAR(20) | CHECK ('asset' / 'liability') | 資産 / 負債 |

```sql
CREATE TABLE accounts (
    code         VARCHAR(20) PRIMARY KEY,
    name         VARCHAR(50) NOT NULL,
    account_type VARCHAR(20) NOT NULL
                 CHECK (account_type IN ('asset','liability'))
);

INSERT INTO accounts VALUES
    ('cash', '現金', 'asset'),
    ('bank', '預金', 'asset');
-- 将来: ('credit_visa', 'VISAカード', 'liability') を追加
```

### 5.2 categories（カテゴリマスタ）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| id | SERIAL | PRIMARY KEY | カテゴリID |
| name | VARCHAR(50) | NOT NULL UNIQUE | カテゴリ名 |
| txn_type | VARCHAR(10) | CHECK ('income' / 'expense') | 収入/支出 |
| sort_order | INTEGER | DEFAULT 0 | 表示順 |
| is_active | BOOLEAN | DEFAULT TRUE | 使わなくなった時の非表示用 |

```sql
CREATE TABLE categories (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(50) NOT NULL UNIQUE,
    txn_type   VARCHAR(10) NOT NULL CHECK (txn_type IN ('income','expense')),
    sort_order INTEGER DEFAULT 0,
    is_active  BOOLEAN DEFAULT TRUE
);

INSERT INTO categories (name, txn_type, sort_order) VALUES
    ('食費',     'expense', 10),
    ('外食',     'expense', 20),
    ('交通費',   'expense', 30),
    ('日用品',   'expense', 40),
    ('光熱費',   'expense', 50),
    ('家賃',     'expense', 60),
    ('医療',     'expense', 70),
    ('趣味',     'expense', 80),
    ('その他',   'expense', 99),
    ('給料',         'income', 10),
    ('講師料(定期)', 'income', 20),
    ('講師料(単発)', 'income', 30),
    ('その他',       'income', 99);
```

### 5.3 transactions（取引明細）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| id | SERIAL | PRIMARY KEY | 取引ID |
| txn_date | DATE | NOT NULL | 取引日 |
| account_code | VARCHAR(20) | FK → accounts | 口座 |
| category_id | INTEGER | FK → categories | カテゴリ |
| amount | INTEGER | CHECK (amount > 0) | 金額（円・正の整数） |
| memo | TEXT | | 備考（例: コンビニ） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | レコード作成日時 |

```sql
CREATE TABLE transactions (
    id           SERIAL PRIMARY KEY,
    txn_date     DATE NOT NULL,
    account_code VARCHAR(20) NOT NULL REFERENCES accounts(code),
    category_id  INTEGER NOT NULL REFERENCES categories(id),
    amount       INTEGER NOT NULL CHECK (amount > 0),
    memo         TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_txn_date ON transactions(txn_date);
```

> **メモ**: 金額は正の整数のみ。収入か支出かは `categories.txn_type` で判定する。

### 5.4 initial_balances（初期残高）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| account_code | VARCHAR(20) | PRIMARY KEY, FK → accounts | 口座 |
| amount | INTEGER | NOT NULL | 初期額 |
| set_date | DATE | NOT NULL | 設定日 |

```sql
CREATE TABLE initial_balances (
    account_code VARCHAR(20) PRIMARY KEY REFERENCES accounts(code),
    amount       INTEGER NOT NULL,
    set_date     DATE NOT NULL
);
```

> **重要**: アプリ開始時点で1回だけ登録。残高計算の起点となる。

### 5.5 transfers（口座間振替）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| id | SERIAL | PRIMARY KEY | 振替ID |
| txn_date | DATE | NOT NULL | 振替日 |
| from_account_code | VARCHAR(20) | FK → accounts | 振替元 |
| to_account_code | VARCHAR(20) | FK → accounts | 振替先 |
| amount | INTEGER | CHECK (amount > 0) | 金額 |
| memo | TEXT | | 備考 |

```sql
CREATE TABLE transfers (
    id                SERIAL PRIMARY KEY,
    txn_date          DATE NOT NULL,
    from_account_code VARCHAR(20) NOT NULL REFERENCES accounts(code),
    to_account_code   VARCHAR(20) NOT NULL REFERENCES accounts(code),
    amount            INTEGER NOT NULL CHECK (amount > 0),
    memo              TEXT
);
```

> **理由**: ATMで銀行→現金おろす場合など。`transactions` に混ぜると収支が二重計上される。

## 6. 残高計算ロジック

カラムには持たず、SQLで都度計算する。

```
残高(D日, 口座X) = initial_balances.amount(X)
                + Σ(D日以前のincome取引のamount)
                − Σ(D日以前のexpense取引のamount)
                + Σ(D日以前のXへの振替)
                − Σ(D日以前のXからの振替)
```

- **前日比** = 残高(今日) − 残高(昨日)
- **月内収支** = 当月の収入合計 − 当月の支出合計
- **月リセット** = 表示上のリセットのみ（過去データは保持）

## 7. アプリのメニュー構成

```
==== 家計簿アプリ ====
1. 今日の取引を入力
2. 今日のサマリーを表示
3. 月内収支を表示
4. 過去の取引を確認
5. カテゴリを追加
6. 残高を確認
9. 終了
```

## 8. 表示イメージ

```
=== 2026年5月10日（日）===
[今日の取引]
  支出  食費     ¥1,200  (現金)  コンビニ
  収入  講師料  ¥15,000  (預金)  土曜レッスン

[残高]
  現金:  ¥48,300
  預金: ¥315,000
  合計: ¥363,300  (前日比 +¥13,800)

[今月の収支] (5月)
  収入  ¥85,000 / 支出 ¥42,300 / 差引 +¥42,700
  支出内訳: 食費 ¥18,500(44%) / 交通費 ¥8,200(19%) ...
```

## 9. 実装フェーズ計画

| フェーズ | 内容 | タイミング |
|---------|------|----------|
| Phase 1 | 関数ベースで動くものを作る | 現在の学習レベルで着手可能 |
| Phase 2 | クラスでリファクタリング | クラス学習後 |
| Phase 3 | pandasで分析・可視化 | pandas学習時 |

### ファイル構成（予定）

```
~/PycharmProjects/Practice/budget_app/
├── pyproject.toml   # uv の依存定義（psycopg 等）
├── main.py          # エントリーポイント（メニュー表示・入力ループ）
├── db.py            # DB接続管理
├── repository.py    # CRUD操作（INSERT, SELECT）
├── reports.py       # 集計（合計、前日比、月内収支）
└── config.py        # 接続情報（後でenvファイル化）
```

> **メモ**: `pyproject.toml` は `uv init --no-readme ~/PycharmProjects/Practice/budget_app` で雛形を生成できる。

## 10. 設計上の決定事項

| 論点 | 決定 |
|------|------|
| データ粒度 | 1取引1レコード |
| 収入の扱い | 給料・講師料など含めて記録 |
| カテゴリ | 提案リスト採用、追加可能な仕組みを残す |
| クレジットカード | 現状デビット中心のため不要、将来追加できる設計 |
| 定期収入のテンプレ化 | 毎月変動するため不要 |
| 口座間振替 | 専用テーブルで管理 |

## 11. 将来の拡張余地

- **クレジットカード対応**: `accounts` テーブルに `account_type='liability'` のレコードを追加するだけで導入可能
- **カテゴリ追加**: アプリ内メニューから追加可能（`is_active` で非表示制御も可）
- **レシート画像認識**: Phase 2以降。OCR + カテゴリ自動推定など
- **pandas分析**: 月次・カテゴリ別の支出推移、平均化、予測

## 12. 次のステップ候補

- [ ] `uv venv ~/.venvs/budget_app` で専用仮想環境を作成
  - 既存の `chord_env`（音楽解析用）と同じ `~/.venvs/` 配下に揃える設計。`uv` 管理 venv を一箇所で見渡せる
- [ ] `uv pip install psycopg[binary]` で PostgreSQL ドライバを導入
  - `psycopg` v3 系の C拡張バンドル版。コンパイル不要ですぐ動かせる
  - Phase 3 で性能要件が出た場合は `psycopg[c]`（システム libpq に動的リンク）への切り替えも検討可
- [ ] DDL（CREATE文）をファイルにまとめてDB構築
- [ ] Python側のファイル骨組みと主要関数のシグネチャ作成
- [ ] 残高計算SQLのプロトタイプ作成
- [ ] Phase 1 の実装着手

---

**関連ノート**: [[Python学習ログ]] / [[PostgreSQL学習ログ]]
