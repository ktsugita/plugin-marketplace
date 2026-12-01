# 公式スキル（`hk-configure`、`hk-debug`）の導入

`mise use hk`（既定の `packslip:github.com/jdx/hk` バックエンド）で入れると、公式スキル `hk-configure` と `hk-debug` が一緒に取得されます。

1. `mise.toml` に次を書きます。
   ```toml
   [settings.skills]
   auto_sync = true
   prune = true
   ```
2. `.gitignore` にリンクと管理ファイルを追加します（プロジェクト固有のスキルを消さないよう、ディレクトリ全体ではなく名前で指定します。Antigravity CLI を使う人は各自の `mise.local.toml` 等で `skills.dir = ".agents/skills"` に合わせます）。
   ```gitignore
   .claude/skills/hk-configure
   .claude/skills/hk-debug
   .claude/skills/.mise-skills.json
   ```
3. `mise use hk`（導入済みなら `mise skills sync`）を実行してリンクを張ります。
   - `mise skills ls` に出ないときは、`mise.lock` に packslip 以外のバックエンドが記録されています。`mise backends switch -n hk` で確かめてから `mise backends switch hk` で切り替えます。
