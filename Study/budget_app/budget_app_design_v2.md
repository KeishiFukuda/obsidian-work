---
title: 家計簿アプリ 設計メモ v2
created: 2026-05-10
updated: 2026-05-10
tags: [python, postgresql, project, budget-app]
version: 2.0
---

# 家計簿アプリ 設計メモ v2

> **v2 での更新点**: 修正・削除方針、入力検証ルール、初回セットアップフロー、トランザクション境界、接続情報管理の5項目を確定。スキーマに `reverses_id` カラムを追加。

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
| **取消レコード方式の採用**      | 監査証跡を残す、会計の正攻法。Phase 2で本実装、スキーマは今準備 |
| **段階的実装**            | Phase 1で動くものを作り、Phase 2でクラス化・本格化 |

## 4. テーブル一覧

| テーブル名 | 役割 |
|-----------|------|
| `accounts` | 口座マスタ（現金・預金・電子マネー、将来クレジット） |
| `categories` | カテゴリマスタ（食費・交通費・給料など） |
| `transactions` | 取引明細（日々の収入・支出） |
| `initial_balances` | アプリ開始時点の初期残高 |
| `transfers` | 口座間振替（ATM出金・電子マネーチャージなど） |

## 5. スキーマ詳細

### 5.1 accounts（口座マスタ）

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| code | VARCHAR(20) | PRIMARY KEY | 口座コード（例: 'cash', 'bank', 'famipay'） |
| name | VARCHAR(50) | NOT NULL | 表示名（例: '現金', '預金', 'ファミペイ'） |
| account_type | VARCHAR(20) | CHECK ('asset' / 'liability') | 資産 / 負債 |

```sql
CREATE TABLE accounts (
    code         VARCHAR(20) PRIMARY KEY,
    name         VARCHAR(50) NOT NULL,
    account_type VARCHAR(20) NOT NULL
                 CHECK (account_type IN ('asset','liability'))
);

-- 初期データ（現状）
INSERT INTO accounts VALUES
    ('cash',    '現金',     'asset'),
    ('bank',    '預金',     'asset'),
    ('famipay', 'ファミペイ', 'asset');

-- 将来追加例
-- ('paypay',      'PayPay',     'asset'),
-- ('suica',       'Suica',      'asset'),
-- ('credit_visa', 'VISAカード',  'liability');
```

> **アプリ決済（電子マネー）の扱い**: 
> ファミペイ・PayPay などのチャージ式決済は `accounts` に
> `account_type='asset'` で追加する。チャージは `transfers` で記録。
> カテゴリ追加は不要（用途と決済手段は別概念のため）。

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

### 5.3 transactions（取引明細）⭐ v2 で更新

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| id | SERIAL | PRIMARY KEY | 取引ID |
| txn_date | DATE | NOT NULL | 取引日 |
| account_code | VARCHAR(20) | FK → accounts | 口座 |
| category_id | INTEGER | FK → categories | カテゴリ |
| amount | INTEGER | CHECK (amount > 0) | 金額（円・正の整数） |
| memo | VARCHAR(200) | | 備考（例: コンビニ） |
| **reverses_id** | **INTEGER** | **FK → transactions(id)** | **取消対象のID（取消レコードのみ設定）** |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | レコード作成日時 |

```sql
CREATE TABLE transactions (
    id           SERIAL PRIMARY KEY,
    txn_date     DATE NOT NULL,
    account_code VARCHAR(20) NOT NULL REFERENCES accounts(code),
    category_id  INTEGER NOT NULL REFERENCES categories(id),
    amount       INTEGER NOT NULL CHECK (amount > 0),
    memo         VARCHAR(200),
    reverses_id  INTEGER REFERENCES transactions(id),
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_txn_date ON transactions(txn_date);
CREATE INDEX idx_reverses_id ON transactions(reverses_id);
```

> **メモ**: 金額は正の整数のみ。収入か支出かは `categories.txn_type` で判定する。
> `reverses_id` は Phase 2 で本格利用。Phase 1 では NULL のままで運用。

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

### 5.5 transfers（口座間振替）⭐ v2 で更新

| カラム | 型 | 制約 | 説明 |
|--------|----|----|------|
| id | SERIAL | PRIMARY KEY | 振替ID |
| txn_date | DATE | NOT NULL | 振替日 |
| from_account_code | VARCHAR(20) | FK → accounts | 振替元 |
| to_account_code | VARCHAR(20) | FK → accounts | 振替先 |
| amount | INTEGER | CHECK (amount > 0) | 金額 |
| memo | VARCHAR(200) | | 備考 |
| **reverses_id** | **INTEGER** | **FK → transfers(id)** | **取消対象のID** |

```sql
CREATE TABLE transfers (
    id                SERIAL PRIMARY KEY,
    txn_date          DATE NOT NULL,
    from_account_code VARCHAR(20) NOT NULL REFERENCES accounts(code),
    to_account_code   VARCHAR(20) NOT NULL REFERENCES accounts(code),
    amount            INTEGER NOT NULL CHECK (amount > 0),
    memo              VARCHAR(200),
    reverses_id       INTEGER REFERENCES transfers(id),
    CHECK (from_account_code <> to_account_code)
);
```

> **理由**: ATMで銀行→現金おろす場合、銀行→ファミペイへチャージなど。
> `transactions` に混ぜると収支が二重計上される。
> CHECK 制約で同口座振替を物理的に禁止。

## 6. 残高計算ロジック

カラムには持たず、SQLで都度計算する。取消レコードは集計から除外する。

```
残高(D日, 口座X) = initial_balances.amount(X)
                + Σ(D日以前のincome取引のamount)        [有効レコードのみ]
                − Σ(D日以前のexpense取引のamount)       [有効レコードのみ]
                + Σ(D日以前のXへの振替)                  [有効レコードのみ]
                − Σ(D日以前のXからの振替)                [有効レコードのみ]
```

**「有効レコード」の定義**：
- `reverses_id IS NULL`（取消レコード自体ではない）
- かつ、別レコードから取り消されていない（`id NOT IN (SELECT reverses_id FROM ... WHERE reverses_id IS NOT NULL)`）

- **前日比** = 残高(今日) − 残高(昨日)
- **月内収支** = 当月の収入合計 − 当月の支出合計
- **月リセット** = 表示上のリセットのみ（過去データは保持）

> Phase 2 でビュー化して隠蔽する想定（`active_transactions`、`active_transfers`）。

## 7. アプリのメニュー構成

```
==== 家計簿アプリ ====
1. 今日の取引を入力
2. 今日のサマリーを表示
3. 月内収支を表示
4. 過去の取引を確認
5. カテゴリを追加
6. 残高を確認 / 初期残高を編集
7. データリセット（学習用、Phase 2で削除予定）
9. 終了
```

## 8. 表示イメージ

```
=== 2026年5月10日（日）===
[今日の取引]
  支出  食費     ¥1,200  (現金)      コンビニ
  支出  食費       ¥580  (ファミペイ)  ファミマ昼食
  収入  講師料  ¥15,000  (預金)      土曜レッスン

[残高]
  現金:        ¥48,300
  預金:       ¥315,000
  ファミペイ:    ¥3,200
  合計:       ¥366,500  (前日比 +¥13,220)

[今月の収支] (5月)
  収入  ¥85,000 / 支出 ¥42,300 / 差引 +¥42,700
  支出内訳: 食費 ¥18,500(44%) / 交通費 ¥8,200(19%) ...
```

## 9. 実装フェーズ計画

| フェーズ | 内容 | タイミング |
|---------|------|----------|
| Phase 1 | 関数ベースで動くものを作る | 現在の学習レベルで着手可能 |
| Phase 2 | クラスでリファクタリング、取消レコード機能本実装 | クラス学習後 |
| Phase 3 | pandasで分析・可視化 | pandas学習時 |

### ファイル構成（予定）

```
~/PycharmProjects/Practice/budget_app/
├── pyproject.toml      # uv の依存定義（psycopg 等）
├── .gitignore          # Git管理外ファイル定義
├── .env.example        # 環境変数テンプレート（Phase 2で利用）
├── README.md
├── sql/
│   ├── 01_schema.sql   # CREATE TABLE 群（DDL）
│   ├── 02_seed.sql     # 初期データ投入（accounts, categories）
│   └── 99_drop_all.sql # 全テーブル削除（やり直し用）
├── src/
│   ├── main.py         # エントリーポイント（メニュー表示・入力ループ）
│   ├── db.py           # DB接続管理
│   ├── repository.py   # CRUD操作（INSERT, SELECT）
│   ├── reports.py      # 集計（合計、前日比、月内収支）
│   ├── validators.py   # 入力検証ロジック
│   ├── setup.py        # 初回セットアップフロー
│   └── config.py       # 接続情報
└── tests/              # Phase 2 で導入予定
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
| 電子マネー（ファミペイ等） | 口座として管理（`account_type='asset'`） |
| 修正・削除方針 | 取消レコード方式（Phase 2で本実装） |
| 入力検証 | DB層 + Python層の2層構造 |
| 初回セットアップ | 自動遷移方式 |
| トランザクション | Phase 1: with パターン、Phase 2: カスタムCM |
| 接続情報管理 | Phase 1: Unixソケット、Phase 2: .env |

## 11. 将来の拡張余地

- **クレジットカード対応**: `accounts` テーブルに `account_type='liability'` のレコードを追加するだけで導入可能
- **カテゴリ追加**: アプリ内メニューから追加可能（`is_active` で非表示制御も可）
- **レシート画像認識**: Phase 2以降。OCR + カテゴリ自動推定など
- **pandas分析**: 月次・カテゴリ別の支出推移、平均化、予測
- **電子マネーグループ化**: `accounts` に `group_name` カラム追加で「電子マネー」一括集計表示

## 12. 次のステップ候補

- [ ] `uv venv ~/.venvs/budget_app` で専用仮想環境を作成
- [ ] `uv pip install psycopg[binary]` で PostgreSQL ドライバを導入
- [ ] DDL（CREATE文）をファイルにまとめてDB構築（`sql/01_schema.sql`、`sql/02_seed.sql`）
- [ ] Python側のファイル骨組みと主要関数のシグネチャ作成
- [ ] 残高計算SQLのプロトタイプ作成
- [ ] Phase 1 の実装着手

---

## 13. 修正・削除ポリシー（v2 新規）

### 採用方式：取消レコード方式（B方式）

データを物理的に書き換えたり削除したりせず、**打ち消しレコードを追加することで修正を表現する**方式。会計の正攻法。

### 修正の流れ（誤入力 ¥5,000 を ¥500 に修正する例）

1. **元レコード（残す）**
   ```
   id=42, 2026-05-10, 食費, ¥5,000, 現金, コンビニ, reverses_id=NULL
   ```

2. **取消レコードを追加**
   ```
   id=43, 2026-05-10, 食費, ¥5,000, 現金, [取消]42を訂正, reverses_id=42
   ```

3. **正しいレコードを追加**
   ```
   id=44, 2026-05-10, 食費, ¥500, 現金, コンビニ, reverses_id=NULL
   ```

集計時には `id=42 + id=43` が打ち消し合い、`id=44` の ¥500 だけが残高に反映される。

### 段階的導入

| フェーズ | 実装内容 |
|---------|---------|
| Phase 1 | スキーマに `reverses_id` カラム追加のみ。修正・削除機能は未実装。誤入力時は DBeaver で直接修正で対応 |
| Phase 2 | 取消ロジックを実装。`Transaction.reverse()` メソッド、集計クエリの取消除外、ビュー化など |

### 学習効果

- 会計の基本概念（仕訳・複式簿記の発想）に触れられる
- SQLの応用（CTE、JOIN、`NOT IN`）の良い題材
- 「消さない設計」の発想を学べる（実務では監査ログ、イベントソーシング等で頻出）

## 14. 入力検証ルール（v2 新規）

### 2層構造で実装

1. **DB層（CHECK制約）**: 不正データを物理的に弾く
2. **Python層**: ユーザー体験を考えた検証（警告メッセージ、再入力プロンプト）

### 検証ルール一覧

| 項目 | ルール | 実装層 |
|------|--------|--------|
| 日付：未来日 | 警告のみ、許可（家賃前納などのケース対応） | Python層 |
| 日付：1年以上前 | 警告のみ、許可 | Python層 |
| 日付：不正形式 | エラー、再入力 | Python層 |
| 金額：ゼロ・負数 | 拒否 | DB層（CHECK制約） |
| 金額：100万円超 | 警告、確認後許可（桁ミス検知） | Python層 |
| メモ | 任意、最大200文字 | DB層（VARCHAR(200)） + Python層 |
| カテゴリ整合性 | txn_typeでフィルタ表示するため自然防止 | Python層 |
| 同口座振替 | 拒否 | DB層（CHECK制約） + Python層 |
| 残高不足振替 | 警告のみ、許可（後日入力時のタイミングずれ対応） | Python層 |

### 実装イメージ

```python
# validators.py
from datetime import date, timedelta

def validate_amount(amount: int) -> tuple[bool, str | None]:
    """金額の検証。(OK?, 警告メッセージ) を返す"""
    if amount <= 0:
        return False, "金額は1円以上を入力してください"
    if amount > 1_000_000:
        return True, f"⚠ 高額です（¥{amount:,}）。よろしいですか？"
    return True, None


def validate_date(d: date) -> tuple[bool, str | None]:
    """日付の検証"""
    today = date.today()
    if d > today:
        return True, f"⚠ 未来日です（{d}）。よろしいですか？"
    if d < today - timedelta(days=365):
        return True, f"⚠ 1年以上前の日付です（{d}）。よろしいですか？"
    return True, None
```

## 15. 初回セットアップフロー（v2 新規）

### 採用方式：自動遷移方式（A方式）

通常起動時に `initial_balances` テーブルをチェックし、空なら強制的に「初期残高入力モード」へ遷移する。

### フロー

```
$ python main.py
==== 家計簿アプリ ====
初期残高がまだ登録されていません。
セットアップを開始します。

[初期残高入力]
日付（今日: 2026-05-10）: 
現金:    ¥48,300
預金:   ¥315,000
ファミペイ: ¥3,200

確認 [y/n]: y
セットアップ完了。メインメニューへ移動します。

==== 家計簿アプリ ====
1. 今日の取引を入力
...
```

### 実装イメージ

```python
# main.py
def main():
    if not is_initialized():
        run_initial_setup()
    show_main_menu()


# setup.py
def is_initialized() -> bool:
    """initial_balances にレコードが1件以上あればTrue"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM initial_balances")
            count = cur.fetchone()[0]
    return count > 0


def run_initial_setup():
    """全口座の初期残高を入力させる"""
    # accounts テーブルから口座一覧を取得
    # 各口座の残高をユーザーに入力させる
    # initial_balances にトランザクションでINSERT
    ...
```

### 関連方針

| 項目 | 方針 |
|------|------|
| 既存口座の初期残高修正 | UPDATE許可、強い警告表示 |
| 新規口座追加時の初期残高 | メニュー6（残高を確認）内に統合 |
| 全データリセット | Phase 1で実装（学習用）、Phase 2で削除 or パスワード保護化 |

## 16. トランザクション境界（v2 新規）

### 基本方針

| フェーズ | 方針 |
|---------|------|
| Phase 1 | `with get_connection()` パターンに統一。複数SQLは `with conn.transaction():` で明示 |
| Phase 2 | カスタムコンテキストマネージャー（`@contextmanager` の `db_session()`）で隠蔽化 |

### トランザクション必須箇所

| 操作 | 要否 | 理由 |
|------|------|------|
| 単一取引のINSERT | 自動（with で十分） | 単一クエリ |
| 振替のINSERT | 自動（with で十分） | 単一クエリ |
| **初期セットアップ（複数口座）** | 🔴 必須 | 複数INSERT、原子性必要 |
| 1日分まとめて入力 | 推奨 | 一括失敗時の挙動を綺麗に |
| **取消レコード方式の修正（Phase 2）** | 🔴 必須 | 取消+新規の2INSERT |
| カテゴリ追加 | 自動（with で十分） | 単一クエリ |
| **データリセット** | 🔴 必須 | 複数テーブルのDELETE |

### 実装ルール（Phase 1）

```python
# db.py
import psycopg
from config import DB_CONFIG

def get_connection():
    return psycopg.connect(**DB_CONFIG)


# repository.py 例：初期セットアップ
def insert_initial_balances(balances: dict[str, int], set_date: date):
    with get_connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                for account_code, amount in balances.items():
                    cur.execute(
                        "INSERT INTO initial_balances VALUES (%s, %s, %s)",
                        (account_code, amount, set_date)
                    )
        # transaction() の with を抜けると COMMIT
        # 途中で例外なら全部 ROLLBACK
```

### Phase 2 で導入予定のカスタムCM

```python
from contextlib import contextmanager

@contextmanager
def db_session():
    with get_connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                yield cur

# 使う側
with db_session() as cur:
    cur.execute("INSERT ...")
    cur.execute("INSERT ...")
```

## 17. 接続情報の管理とセキュリティ（v2 新規）

### 基本方針

| フェーズ | 方針 |
|---------|------|
| Phase 1 | Unixソケット接続。`config.py` に最小限の設定のみ、ユーザー名は `os.environ['USER']` |
| Phase 2 以降 | 必要に応じて `.env` + `python-dotenv` に移行 |

### 前提

Homebrew で入れた PostgreSQL は、デフォルトで**パスワード認証なしのローカル接続**が許可されている（`peer` 認証）。よってローカル開発のみなら、パスワード自体が不要。

### Phase 1 の実装

```python
# config.py
import os

DB_CONFIG = {
    "dbname": "practice_db",
    "user": os.environ.get("USER"),  # macOSのログインユーザー名を自動取得
    # host, port, password すべて不要 → ローカルUnixソケット経由で接続
}
```

### Phase 2 の実装（参考）

```python
# config.py
from dotenv import load_dotenv
import os

load_dotenv()

DB_CONFIG = {
    "host":     os.getenv("DB_HOST"),
    "dbname":   os.getenv("DB_NAME"),
    "user":     os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "port":     os.getenv("DB_PORT"),
}
```

### .gitignore（Phase 1から完備）

```gitignore
# .gitignore
.env
.env.local
__pycache__/
*.pyc
.venv/
.idea/
.DS_Store
*.log
```

### セキュリティ鉄則

- ❌ `config.py` に実際のパスワードを書いて Git にコミット
- ❌ `.env` を `.gitignore` に追加し忘れ
- ❌ パスワードを Slack やチャットに貼る
- ❌ `print(DB_CONFIG)` でログ出力（パスワードが流出）

学習段階で身につけておくと一生役立つ。

---

**関連ノート**: [[Python学習ログ]] / [[PostgreSQL学習ログ]] / [[家計簿アプリ_設計議論ログ]]
