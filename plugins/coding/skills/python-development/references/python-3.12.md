# Python 3.12 開発ガイド

Python 3.12 環境を対象とするコード開発での構文と機能のガイドラインです。

## 構文および機能の適用指針

### 1. 型パラメータ構文 (PEP 695)

ジェネリック関数、ジェネリッククラス、型エイリアスの定義には PEP 695 の型パラメータ構文を使用してください。
旧来の `TypeVar` や `Generic`、`TypeAlias` の明示的なインポートは不要です。

| 旧来の書き方（非推奨） | Python 3.12 推奨パターン |
|------------------------|--------------------------|
| `from typing import TypeVar, Generic`<br>`T = TypeVar("T")`<br>`def first(items: list[T]) -> T: ...` | `def first[T](items: list[T]) -> T: ...` |
| `class Stack(Generic[T]): ...` | `class Stack[T]: ...` |
| `from typing import TypeAlias`<br>`Point: TypeAlias = tuple[float, float]` | `type Point = tuple[float, float]` |

### 2. f-strings 構文制限の撤廃 (PEP 701)

f-strings の式の中で、同じ引用符の再利用、複数行、バックスラッシュ、インラインコメントを書けます。一時変数や引用符の使い分けで避けず、直接書いてください。

### 3. メソッドオーバーライドの明示 (PEP 698)

基底クラスのメソッドをオーバーライドするときは、シグネチャの不整合やリファクタリング漏れを防ぐため、`typing.override` を付けてください。

### 4. シーケンスのバッチ処理 (`itertools.batched`)

シーケンスやイテラブルを固定長のチャンクに分割するときは、自作ループやスライスではなく `itertools.batched` を使ってください。
