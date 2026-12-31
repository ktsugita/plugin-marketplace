# プロジェクト文書（CONTRIBUTING.md・CODING_STANDARDS.md・ADR）の作成指針

リポジトリに既存の `CONTRIBUTING.md`、`CODING_STANDARDS.md`、`docs/adr/` がある場合は、その構成と方針を優先し、必要な差分だけを更新します。存在しない場合のみ、プロジェクトの構成に合わせて新規に作成します。

## 役割分担と重複の回避

- `CONTRIBUTING.md` には、環境構築、点検・テストの実行、変更の提出手順を書きます。
- `CODING_STANDARDS.md` には、PSScriptAnalyzer が自動検査できない規約と、プロジェクト固有の判断基準を書きます。
- `docs/adr/`（ADR）には、設計上の決定とその理由、検討した代替案、影響を書きます。
- 設定ファイルやコードを見ても分からないリポジトリ固有の知識（非自明な運用手順、回避策、判断基準など）は、ローカルスキル（`.claude/skills/` または `.agents/skills/`）に書きます。
- `psresources.psd1`、`PSScriptAnalyzerSettings.psd1`、`hk.pkl`、`mise.toml` に書いた値（除外ルール一覧やモジュールの版など）は文書へ転記せず、設定ファイルを参照先として示します。設定と文書が食い違うのを防ぐためです。

## `CONTRIBUTING.md` に含める項目

- **環境構築**: `pwsh`、`mise`、依存モジュール（`psresources.psd1` と `Install-PSResource`）の導入手順、`.env.example` から `.env` を用意する手順（プロジェクトに存在する場合）。
- **点検とテスト**: `mise run fix`、`mise run check` の用途と実行方法。`mise` タスクがない場合は、`scripts/lint.ps1` と `scripts/test.ps1` の実行方法を書きます。
- **依存とロックファイル**: `mise.lock` などの更新差分をコミットに含めること、依存モジュールは `psresources.psd1` で管理すること。
- **変更の出し方**: リポジトリ固有のブランチ運用、コミットメッセージ規約、PR の手順（決まっている場合のみ）。

## `CODING_STANDARDS.md` に含める項目

- **対象 PowerShell バージョン**: `#Requires -Version` または `.psd1` の `PowerShellVersion` を正本とし、Windows PowerShell 5.1 互換の要否を示します。
- **ツールが検査しない規約**: 先頭 3 行（`Set-StrictMode`、`$ErrorActionPreference`、`$PSNativeCommandUseErrorActionPreference`）、コメントベースヘルプ、`[OutputType()]`、BOM 付き UTF-8 の対象など、プロジェクトで決めた判断を書きます。
- **検査の抑止ルール**: `SuppressMessageAttribute` や `PSScriptAnalyzerSettings.psd1` の `ExcludeRules` を使うときは理由を添え、抑止する範囲を最小にすることを定めます。
- **テスト方針**: `tests/` 配下の `*.Tests.ps1` の配置、Pester の `Mock` やアサーション（クラシックな `Should -Be` など）の扱い。

## ADR（`docs/adr/`）に書く内容

`mattpocock-skills` の `domain-modeling` が入っている場合はその手順を優先します。入っていない場合は、次の構成で記録します。

- **配置とファイル名**: 既存の命名規則があればそれに合わせます。なければ `docs/adr/0001-<短い要約>.md` のように連番で置きます。
- **記載項目**: 状態（提案 / 採用 / 置換済み など）、背景と課題、決定内容、検討した代替案と選ばなかった理由、影響と制約。
- **更新方法**: 過去の決定は原則として書き換えずに残します。決定を変えるときは新しい ADR を追加し、旧 ADR の状態を「置換済み」にして新しい ADR を参照します。

`psresources.psd1` や `hk.pkl`、`mise.toml` の構成例は `references/toolchain.md`、`pwsh` の導入は `references/pwsh-install.md`、Windows PowerShell 5.1 互換は `references/windows-powershell-5.1.md` に従います。
