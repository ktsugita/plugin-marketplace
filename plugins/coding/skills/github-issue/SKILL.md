---
name: github-issue
description: gh issue のコマンドを実行する前に、必ず使う。Issue の書き方や扱いで迷ったときにも使う。
license: MIT
---

# GitHub Issue の案内

## 操作の段階と前提

- 書き込み（`gh issue create`、`comment`、`edit`、`close`、`reopen`）は他の人に見えるため、送り先のリポジトリと内容（タイトル、本文、変更項目）を示して確認を取ってから実行します。ただし、着手するときに自分を担当へ加える操作は、確認を取らずに実行します(「着手する」を参照)。`delete`、`transfer`、`lock`、`pin` は使いません。
- リポジトリの規約（`.github/ISSUE_TEMPLATE/`、`CONTRIBUTING.md`、`AGENTS.md`）があればそれに従います。
- 書き込みの前に `gh auth status` と送り先（`gh repo view --json nameWithOwner --jq .nameWithOwner`）を確かめます。未ログイン時の `gh auth login` は対話式のためコマンドを提示するだけにし、秘密が出る `gh auth token` や `--show-token` は使いません。

## 場面ごとの手順

### 探す、読む

- 検索には `--state all` を付けます（`gh issue list --search "<キーワード>" --state all`）。付けないと、閉じた Issue が出ません。
- コメントを読むときは、`gh issue view <番号> --comments` に加えて `gh issue view <番号>` も実行します。`--comments` は、本文を出さないためです。

### 作る

1. 既存の Issue を検索し、同じ話題があれば新規作成ではなく既存へのコメントを提案します。
2. テンプレートがあればそれに沿い、なければ読む人が再現・判断できる項目で下書きします。言語は既存の Issue に合わせます。
3. 本文は公開リポジトリでは誰でも読めるため、下書きからトークン、パスワード、鍵などの認証情報を取り除き、送り先・タイトル・本文を示して確認を取ります。
4. `gh issue create` は、`--title` と `--body` がないと対話式の入力を始めて止まります。複数行の本文はシェルの種類によって崩れることもあるため、一時ファイルを使って `gh issue create --title "<タイトル>" --body-file <ファイル>` で作成します。
5. 範囲が大きすぎるときは分割を提案します。`mattpocock-skills` が入っていれば `/mattpocock-skills:to-tickets` を案内し、入っていなければ手動で分けます。

### 着手する

Issue の作業に着手するときは、担当に自分が含まれているかを `gh issue view <番号> --json assignees` で確かめ、含まれていなければ `gh issue edit <番号> --add-assignee @me` で加えます。着手とは、Issue の番号を含む作業ブランチを切るとき、または Issue の対応を頼まれて実装を始めるときです。読む、調べる、コメントするだけのときは加えません。

- 着手の依頼を担当になる意思表示とみなし、確認は取らずに実行して、実行したことを報告します。
- ほかの人が担当にいても、その人を外さずに自分を加えます。加える前に「<ほかの人> が担当です。自分も加えます」と伝えます。担当を外す操作は行いません。
- 書き込み権限がなくエラーになったときは、再試行せずに加えられなかったことを伝え、作業は続けます。

### コメントする、閉じる、PR と結びつける

- コメントは下書きを示して確認を取り、`gh issue comment <番号> --body-file <ファイル>` で投稿します。
- 紐づく PR があり、PR のベースがデフォルトブランチなら、PR 本文の `Closes #番号` による自動クローズに任せます。デフォルトブランチ以外向けの PR や閉じない関連づけには `Refs #番号` を使います（PR 本文の作成は `github-pr` スキル）。
- PR なしで直接閉じるときは、確認を取って `gh issue close <番号> --reason "<種別>" --comment "<理由>"` を実行します。
- ラベル、マイルストーン、プロジェクト、自分以外の担当は利用者が求めたときだけ設定し、ラベルは `gh label list` にあるものから選びます。メンテナーがラベルで状態を管理する場合、`mattpocock-skills` が入っていれば `/mattpocock-skills:triage` を使い、入っていなければリポジトリの規約に従って `gh issue edit` で付け替えます。
