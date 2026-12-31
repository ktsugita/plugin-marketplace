---
name: python-development
description: Python のコードを作成・編集するとき、uv・ruff・ty・pytest でパッケージ管理・型チェック・テストを行うときに使う。
license: MIT
---

# Python 開発ガイドライン

プロジェクトに既存の仕組み（mypy、pyright、独自タスクなど）がある場合はそれを尊重します。新規導入や標準構成では、パッケージ・環境管理に `uv`、品質管理に `ruff`・`ty`・`pytest`、タスクと git フックに `mise` と `hk` を使います。これらのうち未導入のツールがある場合は、既存構成との兼ね合いを確認したうえで `references/toolchain.md` に沿って導入を提案します。

- `pyproject.toml`、`hk.pkl`、`mise.toml` を新規に設定・編集するときは、`references/toolchain.md` を読みます。
- `.env` と `mise.toml` による環境変数・秘密情報の管理は、`references/env-vars.md` を読みます。
- `CONTRIBUTING.md`、`CODING_STANDARDS.md`、ADR（`docs/adr/`）を新規に作成・更新するときは、`references/project-docs.md` を読みます（既存の構成があればそれを優先し、ない場合のみ新規に作成します）。
- Python バージョン固有の新構文・標準ライブラリを使うときや、非推奨・削除された API を確認するときは、対象バージョン（`pyproject.toml` の `requires-python` や `.python-version`）と、それより古いバージョンのリファレンスを、すべて読みます（新しい版のファイルは、古い版の指針に加えて書いてあります）。
  - Python 3.12: `references/python-3.12.md`
  - Python 3.13: `references/python-3.13.md`
  - Python 3.14: `references/python-3.14.md`
  - Python 3.15: `references/python-3.15.md`

## ツールチェーンの要点

- **uv の徹底**: `uv` 本体は `mise use uv` で入れます。Python 本体の管理（`uv python install` / `pin`）、依存追加（`uv add`、`uv add --dev ruff ty pytest`）、同期（`uv sync`）、実行（`uv run`）はすべて `uv` を経由し、`pip` や手動の venv 有効化は使いません。単一ファイルで完結するスクリプトには PEP 723 のインラインメタデータ（`# /// script`）を使います。
- **版の固定と `--locked`**: `ruff`、`ty`、`pytest` は mise の `[tools]` ではなく uv の dev 依存に入れ、`uv.lock` で固定します（`ty` は 0.0.x の間、版ごとに診断や挙動が変わりうるため）。フック、mise タスク、CI で実行する `uv run` には `--locked` を付け、`uv.lock` の意図しない書き換えを防ぎます。
- **mise と hk との役割分担**: `ruff` と `ty` は `hk.pkl` を、`pytest` は mise タスク `test` を正本にし、`pytest` は `pre-push` フックと `mise run check` から呼びます。設定例は `references/toolchain.md` にあります。
- **環境変数の分離**: API キーやトークンなどの秘密情報は `.env`（`.gitignore` で除外し、`.env.example` のみコミット）に置き、非秘密の設定は `mise.toml` の `[env]` に置きます。
- **ターミナル UI**: CLI の進捗表示、表、パネル、ログの視認性向上など UI があった方がよい場合は、`rich` を使った UI を提案します。
- **ログ**: ファイル等に残すログが必要な場合は、標準ライブラリの `logging`（ローテーションや構造化ログを含む）と出力先の `.gitignore` 除外を提案します。`rich` と併用する場合は、画面表示の装飾がファイルに混ざらないよう出力先ごとにフォーマッタを分けます。
- **中断時の処理**: 長時間処理や外部リソースを扱うスクリプト・CLI では、`KeyboardInterrupt`（`Ctrl+C`）による中断時の後始末（コンテキストマネージャや `try ... finally`）、トレースバックを抑えた簡潔な中断メッセージ、終了コード（例: `SIGINT` 時は `130`）を提案します。`SIGTERM` でも後始末や終了コード制御が必要な場合は、既定の即時終了を上書きして例外送出や終了フラグへ変換する `signal` ハンドラの設定もあわせて提案します。

## リポジトリ固有の知識と設計判断

- **ローカルスキル**: 設定ファイルやコードを見ても分からない、そのリポジトリ固有の知識（非自明な運用手順、回避策、判断基準など）が作業で増えたり変わったりしたときは、リポジトリのローカルスキル（既存の `.claude/skills/` または `.agents/skills/` に合わせる）に記録します。該当するスキルがあれば更新し、なければ新規に作成します。
- **ADR（`docs/adr/`）**: 採用したライブラリやツールチェーンの変更、モジュール境界やデータ構造の変更、あとから変えにくい設計上の決定をしたときは、ADR を残します。`mattpocock-skills` の `domain-modeling` が入っていればその手順で記録し、入っていなければ `references/project-docs.md` の構成で記録します。既存の ADR と矛盾する変更をするときは、黙って上書きせず矛盾を明示し、決定を変える場合は新しい ADR で置き換えます。

## 品質検証

変更をコミットまたは PR にする前に、プロジェクトに `mise` と `hk` のタスクがあれば `mise run fix` と `mise run check` を実行します。タスクがなければ `uv run ruff format .`、`uv run ruff check --fix .`、`uv run ty check .`、`uv run pytest` を順に実行して通ることを確かめ、未導入のツール（`mise`、`hk`、`uv`、`ruff`、`ty`、`pytest`）があれば `references/toolchain.md` に沿って導入を提案します。
