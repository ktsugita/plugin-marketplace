---
name: hk
description: git フックを新しく導入するとき、husky・lint-staged・pre-commit・lefthook などから hk に移行するとき、hk の公式スキル（hk-configure、hk-debug）を入れるときに使う。
license: MIT
---

# hk を選ぶ方針と、既存ツールからの移行

git フックの管理には `hk`（設定ファイルは `hk.pkl`）を使い、`mise.toml` で版を管理します。

- `hk.pkl` の書き方は `hk-configure` スキル、フックの失敗やスキップの診断は `hk-debug` スキルに従います。入っていなければ `references/official-skills.md` の手順で入れ、使えない場合は https://hk.jdx.dev/ を参照します。

## 方針

- **ツールの定義**: `hk` とフックで使う linter・formatter は `mise.toml` に定義します（`pkl` CLI は不要。`hk` が Pkl 評価器を内蔵しています）。ただし Python の ruff・ty・pytest は `uv.lock`（`python-development` スキルを参照）、PowerShell の PSScriptAnalyzer・Pester は `psresources.psd1`（`powershell-development` スキルを参照）で固定します。
- **ビルトインの確認**: `Builtins.*` の有無は Web 検索だけで判断せず、ローカルの固定バージョンで `hk builtins`（`mise` 管理下では `mise exec -- hk builtins`）を実行して確認します。必要なビルトインが現在の `hk` にない場合は、必要に応じて `hk` のバージョンを上げます（例: `Builtins.arbitre` は `hk` `v2.18.0` 以上が必要です）。また、`hk.pkl` の `amends` / `import` が参照する `Builtins.pkl` の版と、`hk` 本体の版がずれることがあるため、参照先の版もあわせて確認します。
- **検証と修正の分離**: 検証は `hk check`（変更ファイルのみ、全ファイルは `--all`）、書き換えは `hk fix` に分けます。フック失敗時は `--no-verify` で飛ばさず、`hk check` / `hk fix` で直します。
- **フックの登録**: Git 2.54 以上では `hk install --global --mise`（`global` 層への書き込みのため、コマンドを利用者に提示するだけ。`mise` の絶対パスが記録されます）、古い Git やリポジトリ単位で入れる場合は `hk install --mise` を使います（リポジトリ単位の登録では Git 実行時の `PATH` に `mise` 本体が必要です）。

## 新規導入と既存ツールからの移行

1. `references/official-skills.md` の手順で公式スキルを入れ、`mise use hk` で `hk` を入れます。
2. `hk.pkl` を用意し、`hk validate` で検証します（`amends` / `import` の URL は `hk init` が生成した版をそのまま使います）。
   - 新規、または `husky`・`lint-staged`・`lefthook` からの移行: `hk init` で生成し、既存設定の処理をステップに移します。
   - `pre-commit`（`.pre-commit-config.yaml`）からの移行: `hk migrate pre-commit --output hk.migrated.pkl` で変換して確認します。Builtins にできないフックは `prek` または `pre-commit` ランナーのステップとして残るため、可能な限り hk のステップに書き換えます（残す場合は `.pre-commit-config.yaml` を残し、ランナーも `mise.toml` に定義します）。
3. 既存ツールのフック登録を外し（`pre-commit uninstall`、`lefthook uninstall`、husky の `core.hooksPath` は `git-config` スキルに従い `git config --unset core.hooksPath` を提示）、不要になった旧設定ファイルを削除します。Git 2.54 以上では `hk` が `.git/hooks/` を使わないため、旧フックを外さないと二重に動き続けます。
4. フックを登録し、`hk check --all` が通ることを確かめます。
