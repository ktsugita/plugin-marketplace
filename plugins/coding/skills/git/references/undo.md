# 間違いを戻す

戻す前に、今の状態（`git status`、`git log --oneline -5` など）と、何が失われるかを示してから、`SKILL.md` の「操作の段階」に従って進めます。手元の HEAD が過去に指していた場所は、`git reflog` で探せます。

- push 済みの commit は、`git revert <コミット>` で取り消しの commit を足します。`commit --amend` や `reset` で履歴を書き換えません。マージコミットの `revert` には `-m 1`（マージ先の側を残す指定）が要ります。
- 追跡していないファイルを消すときは、`git clean -n` で一覧を見せてから `git clean -f <パス>` を実行します。

## `main` に直接 commit した、ブランチを切り忘れた

1. `git fetch` のあと、`git log --oneline origin/main..HEAD` で未 push のコミットを確かめます。すでに push 済みなら履歴を書き換えず、リポジトリの管理者に相談するよう案内します。
2. `git switch -c <新しいブランチ名>` でコミットを新しいブランチに移します。
3. コミットが新しいブランチに残ることを伝え、確認を取ってから `git branch -f main origin/main` で `main` を戻します。

## 秘密情報や大きなファイルを commit した

**秘密情報（パスワード、トークン、鍵）は、push 済みなら、その値を失効させることが先です。** ファイルを消して commit し直しても、履歴に残るからです。push 前の値は、手元から出ていないので、失効は必須ではありません。ただし、他の場所（チャット、ログ）に貼った値は、失効させます。迷えば、失効を勧めます。

### まだ commit していない（`add` 済み）

1. `git restore --staged <パス>` で外します。
2. 新しいファイルなら、`.gitignore` に足します。追跡済みのファイルの変更に入っているなら、ファイルから値を取り除いて、`add` し直します。
3. `git diff --staged` で、値が残っていないことを確かめます。

### commit 済み、push 前

`git log --oneline -- <パス>` で、そのファイルを変えたコミットを調べます。

- 秘密が入っているのが直前の commit だけで、そのファイルがその commit で初めて追加されたなら、`git reset --soft HEAD~1` で commit を取り消し（確認を取る）、`git restore --staged <パス>` で外し、`.gitignore` に足してから、commit し直します。
- 古い commit にも入っている、または追跡済みのファイルの変更に入っているなら、ブランチの commit を、1つにまとめ直します。
  1. `git fetch` のあと、ブランチの分岐元を `git merge-base origin/main HEAD` で調べます。
  2. ブランチの commit が1つにまとまることを伝え、確認を取ってから、`git reset --soft <分岐元>` を実行します。
  3. `git restore --staged <パス>` で秘密のファイルを外し（追跡済みなら、値を取り除いて `add` し直し）、`.gitignore` に足します。
  4. `git diff --staged` で、値が残っていないことを確かめて、commit し直します。

今後の追跡を外すには、`git rm --cached <パス>` と `.gitignore` を使います（`.gitignore` だけでは、追跡済みのファイルに効きません）。

### push 済み

値はすでに漏れたものとして扱います。失効が済んでいることを確かめたうえで、履歴の書き換えは、リポジトリの管理者に相談するよう案内します。

大きなファイルは、push 前なら「commit 済み、push 前」と同じ手順で取り除きます（失効は要りません）。push 済みなら、管理者に相談します。
