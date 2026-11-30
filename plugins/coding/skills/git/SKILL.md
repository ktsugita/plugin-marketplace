---
name: git
description: git の書き込み系コマンド（commit、push、pull、merge、reset など）を実行する前に、必ず使う。Git の操作で迷ったり失敗したりしたときにも使う。
license: MIT
---

# Git の書き込み操作

- 間違いを戻すとき（`main` に直接 commit した、秘密情報を commit した、を含む）は、`references/undo.md` を読みます。
- コンフリクトが出たとき（`git status` に `both modified` など）は、`references/conflict.md` を読みます。

## 操作の段階

次の操作は、実行するコマンド、変わること、戻せない範囲を示し、利用者の返事を待ってから実行します。迷えば確認を取る側に倒します。

- 作業を失う・履歴を書き換える操作: `reset`、`restore <パス>`、`clean`、`rebase`、`commit --amend`、`branch -D`、`branch -f`、`stash drop` / `clear`、`merge --abort`、`rebase --abort`、`switch -f`
- 外に出る操作: `push`、`push --force-with-lease`

それ以外の書き込み（`clone`、`switch`、`add`、`commit`、`merge`、`stash`、`revert` など）は、依頼の範囲で進めます。利用者が迷っている・エラーで止まっているときは、次の一手を1つずつ理由を添えて提案します。

`push --force` は使わず、履歴の書き換えが必要な理由を説明したうえで `--force-with-lease` で確認を取ります。

## 前提

- リポジトリの規約（`AGENTS.md`、`CONTRIBUTING.md`、`commit-msg` フック、`git log`）があればそれに従います。規約がなければ、コミットメッセージは日本語の Conventional Commits（`feat`、`fix`、`docs`、`refactor`、`test`、`chore`）にし、AI ツールの帰属行は付けません。
- 設定の読み書きと診断は `git-config` スキルに従います。対話式の `gh auth login` と `gh auth setup-git` は実行せず、コマンドを提示するだけにします。URL 内のトークンを避けるため、素の `git remote -v` や `gh auth token` は使いません。

## 場面ごとの手順

### 始める

- `main` に直接 commit しないよう、`git switch -c <ブランチ名>` で作業ブランチを切ります（Issue があれば `12-fix-typo` のように番号を含めます）。

### commit する

- `.env`、鍵、トークンを含むファイルや差分はステージしません。すでにステージ・コミットされていたら `references/undo.md` に従います。
- 複数行や特殊文字のエスケープ漏れを防ぐため、メッセージは `.git/COMMIT_EDITMSG.tmp` などの一時ファイルに書いて `git commit -F <ファイル>` でコミットし、終了後に一時ファイルを削除します。

### push する

- 送り先のブランチと送るコミット（`git log --oneline @{upstream}..HEAD`）を示して確認を取ります。

### push が拒否された

- `non-fast-forward`（または `fetch first`）で拒否されたら、`git fetch` のあと `git log --oneline HEAD..origin/<ブランチ名>` でリモート側の差分を示し、`git pull --ff-only origin <ブランチ名>` で取り込みます。失敗したら `git merge origin/<ブランチ名>` で取り込みます。

### 認証のエラー

- `Authentication failed`、`could not read Username`、`Permission denied`、`403` が出たら、URL 全体を出さずにスキームだけを確かめます（bash: `git remote get-url origin | grep -o -E '^(https://|ssh://|git@)'`、PowerShell: `(git remote get-url origin) -replace '^(https://|ssh://|git@).*','$1'`）。
- `https://` なら `gh auth status` を確かめ、未ログインなら `gh auth login` と `gh auth setup-git` を提示します。ログイン済みで `403` なら書き込み権限がないため、権限の依頼またはフォークからの PR を案内します。
- SSH で `Permission denied (publickey)` なら、`ssh -T git@github.com` の結果を確認して鍵の登録を案内します。credential helper や WSL との食い違いは `git-config` スキルに従います。
