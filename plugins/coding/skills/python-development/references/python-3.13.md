# Python 3.13 開発ガイド

Python 3.13 環境を対象とするコード開発での構文と機能のガイドラインです。
Python 3.12 で導入された構文（PEP 695 型パラメータなど）に加えて、以下の機能を適用します。

## 構文および機能の適用指針

### 1. 厳格な型絞り込み (`typing.TypeIs` / PEP 742)

型ナローイングを行うユーザー定義関数には、`TypeGuard` より `TypeIs` を優先してください。`TypeIs` は、真の場合だけでなく偽の場合の型絞り込みも、型チェッカーに伝えます（`def is_str(val: object) -> TypeIs[str]:`）。ただし、`TypeIs` の絞り込み後の型は、入力の型に代入できる型でなければなりません。満たさない場合（`list` は不変なので、`list[object]` を `list[str]` に絞る関数など）は、`TypeGuard` を使います。

### 2. 非推奨 API の宣言 (`warnings.deprecated` / PEP 702)

将来廃止予定の関数やクラスには、`@warnings.deprecated("代わりに使うもの")` を付けてください。型チェッカー（`ty` や `pyright`）と実行時の両方で、警告が出ます。

### 3. 削除された標準ライブラリ (PEP 594)

Python 3.13 では、長年非推奨だった標準ライブラリのモジュール（`cgi`、`telnetlib`、`imghdr`、`pipes` など）が削除されました。これらをインポートしないでください。HTTP 処理には `httpx` や `urllib.parse`、シェル実行には `subprocess` や `shutil` を使います。

### 4. フリー・スレッディング対応（実験的機能 / PEP 703）

GIL を無効にしたビルド（free-threaded Python）でマルチスレッド処理を行うときは、共有データ構造へのアクセスに、明示的なロック（`threading.Lock`）を使ってください。
