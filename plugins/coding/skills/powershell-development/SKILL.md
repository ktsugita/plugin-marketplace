---
name: powershell-development
description: PowerShell のスクリプトとモジュール（.ps1、.psm1、.psd1）を作成・編集するとき、Pester や PSScriptAnalyzer を実行・導入するときに使う。
license: MIT
---

# PowerShell 開発ガイドライン

PowerShell 7 以降（`pwsh`）を対象とします。プロジェクトに既存の仕組み（`build.ps1`、psake、InvokeBuild、Pester 5、独自設定など）がある場合はそれを尊重します。未導入のツールや仕組みがある場合は、既存構成との兼ね合いを確認したうえで `references/toolchain.md` に沿って導入を提案します。規約は新しく書くファイルと編集する箇所に適用します。

- ツールチェーン（`psresources.psd1`、`scripts/lint.ps1`、`scripts/test.ps1`、`mise.toml`、`hk.pkl`）を新規導入・確認するときは、`references/toolchain.md` を読みます。
- `pwsh` が未導入・古いとき、または `mise.toml` で `pwsh` の版を固定するときは、`references/pwsh-install.md` を読みます（既存の `pwsh` が最新の LTS 以上なら入れ直しません）。
- Windows PowerShell 5.1（`powershell.exe`）との互換が求められるときは、`references/windows-powershell-5.1.md` を読みます。
- `CONTRIBUTING.md`、`CODING_STANDARDS.md`、ADR（`docs/adr/`）を新規に作成・更新するときは、`references/project-docs.md` を読みます（既存の構成があればそれを優先し、ない場合のみ新規に作成します）。

## 実行と構成の要点

- PowerShell スクリプトの直接実行には `pwsh -NoProfile -File <script.ps1>` を使い、モジュール管理には PSResourceGet（`psresources.psd1` と `Install-PSResource`）を使います。
- `.env` を読み込む標準機能は PowerShell にないため、環境変数は `mise.toml` の `[env]`（および `_.file = ".env"`）で渡し、`$env:NAME` で参照します。
- 拡張子は小文字（`.ps1`、`.psm1`、`.psd1`）に統一し、ファイル名の大文字小文字も実際の綴りに合わせます（`hk` の glob と Linux 環境は大文字小文字を区別するため）。`.gitignore` には Pester の既定出力 `testResults.xml` と `coverage.xml` を含めます。
- **ターミナル UI**: 進捗表示や表・装飾など UI があった方がよい場合は、`Write-Progress`、`Format-Table`、`$PSStyle`（PowerShell 7.2 以降）の活用を提案します。
- **ログ**: ファイル等に残すログが必要な場合は、画面向けのストリーム出力（`Write-Verbose`・`Write-Warning`・`Write-Information`）とファイル出力を分け、出力先の `.gitignore` 除外を提案します。ファイル出力には、ローテーションが必要な場合は `PSLogs` などローテーションを備えたロガーを使い、`Start-Transcript` を使う場合は単体にローテーション機能がないため別途の世代管理を組み合わせます。
- **まとまったデータの授受**: 利用者とのまとまったデータの入出力には、Excel を必要とせずに `.xlsx` を扱える `ImportExcel` モジュール（`Import-Excel`・`Export-Excel`）を選択肢として提案します。
- **中断時の処理**: 長時間処理や外部リソースを扱うスクリプトでは、`try { ... } finally { ... }` による後始末、`Ctrl+C` 等の中断時の簡潔な通知、終了コードの明示を提案します。`pwsh` の起動方法や OS によって中断時の終了コードが変わるため、`130` のような値を一律の前提にせず、対象環境で確認した値をラッパー側で明示します。

## コーディング規約

PSScriptAnalyzer の既定規則に加え、規則が検査しない次の点を守ります。

### 1. 版の宣言と先頭の3行

入口スクリプトの先頭には `#Requires -PSEdition Core` と `#Requires -Version <最新の LTS の major.minor>`（Microsoft Learn のサポートライフサイクルで確認）を置きます（モジュールは `.psd1` の `CompatiblePSEditions = @('Core')` と `PowerShellVersion` に記載）。既存プロジェクトの要件が最新の LTS より古い場合は、引き上げを提案し、据え置くならその版で動くコードを書きます。

入口スクリプトの `param` の直後と、`.psm1` の先頭（呼び出し側の StrictMode が届かないため）には次の3行を置きます。

```powershell
Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
```

- `$ErrorActionPreference = 'Stop'` が無いと、`pwsh -File` が失敗しても終了コード 0 になり、フックや CI が失敗を検出できません。
- 終了コードが非 0 でも正常な外部コマンドを呼ぶ箇所だけ、一時的に `$PSNativeCommandUseErrorActionPreference = $false` にして `$LASTEXITCODE` を検査します。
- 外部コマンドの引数は配列で `& <コマンド> @引数の配列` として渡し、`cmd.exe` / `.bat` / `.cmd` の引数渡しが `Legacy` になる点に注意します。

### 2. 関数・モジュール・出力

- 入口スクリプトと公開関数には `[CmdletBinding()]`、型つき `param`、`.SYNOPSIS` と `.EXAMPLE` を含むコメントベースヘルプを付け、オブジェクトを返す公開関数には `[OutputType()]` を付けます。
- 関数はオブジェクトを直接返し（`Write-Output` は書かない）、ログには `Write-Verbose` / `Write-Warning` / `Write-Information`、致命的エラーには `throw` を使います。
- 外部入力パスは `-LiteralPath` で渡します。OS 分岐には `$IsWindows` / `$IsLinux` / `$IsMacOS` を使います。
- モジュールの公開関数は `.psd1` の `FunctionsToExport` に完全一致で列挙し、`.psm1` 側には `Export-ModuleMember` を書きません（公開リストを1か所に保つため）。

### 3. 文字コード（BOM）

- 非 ASCII（日本語コメントなど）を含む `.ps1`、`.psm1`、`.psd1`、`*.Tests.ps1` は BOM 付き UTF-8 にします（`PSUseBOMForUnicodeEncodedFile` で検出し、`mise run fix` の `lint.ps1 -Fix` で BOM を前置します）。
- BOM 付きファイルには shebang（`#!`）を書けません（Linux カーネルが認識せず終了コード 127 で失敗するため）。
- Excel 向け CSV は `-Encoding utf8BOM` で書き、それ以外の一般ファイルの読み書きは既定の BOM なし UTF-8 に任せます。

### 4. PSScriptAnalyzer の規則抑止

- 個別抑止は `[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PS...', 'Target', Justification = '理由')]`、全体除外は `PSScriptAnalyzerSettings.psd1` の `ExcludeRules`（理由コメントつき）で行います。
- 規則名は `PS` 接頭辞つきの完全名を使い、`Get-ScriptAnalyzerRule -Name <規則名>` で実在を確かめます（存在しない規則名はエラーにならず無視されるため）。コメントによる抑止機能はありません。

## リポジトリ固有の知識と設計判断

- **ローカルスキル**: 設定ファイルやコードを見ても分からない、そのリポジトリ固有の知識（非自明な運用手順、回避策、判断基準など）が作業で増えたり変わったりしたときは、リポジトリのローカルスキル（既存の `.claude/skills/` または `.agents/skills/` に合わせる）に記録します。該当するスキルがあれば更新し、なければ新規に作成します。
- **ADR（`docs/adr/`）**: 採用したモジュールやツールチェーンの変更、モジュール境界やデータ構造の変更、あとから変えにくい設計上の決定をしたときは、ADR を残します。`mattpocock-skills` の `domain-modeling` が入っていればその手順で記録し、入っていなければ `references/project-docs.md` の構成で記録します。既存の ADR と矛盾する変更をするときは、黙って上書きせず矛盾を明示し、決定を変える場合は新しい ADR で置き換えます。

## テスト（Pester 6）と品質検証

テストは `tests/` 配下に `*.Tests.ps1` として置き、Pester 5/6 両対応のクラシックな `Should -Be` アサーションを使います。各ファイルは `BeforeAll` で `$PSScriptRoot` からの相対パスによって対象マニフェストを `Import-Module -Force`（スクリプトなら dot-source）して自己完結させます。

Pester 6 では次の3点に注意します。

- `-ForEach` に `$null` や空配列を渡すと discovery が失敗します。
- `-ParameterFilter` に一致しない `Mock` 呼び出しは実コマンドにフォールバックせずエラーになるため、フィルターなしの既定 `Mock` も置きます。
- 隠しフォルダー内の `*.Tests.ps1` も探索対象になります。

変更をコミットまたは PR にする前に、次を実行してすべての重大度の指摘とテストが通ることを確かめます。

```bash
mise run fix     # 非 ASCII を含むファイルへの BOM 前置（整形は行わない）
mise run check   # PSScriptAnalyzer と Pester
```

`mise` タスクが無いプロジェクトでは、`scripts/lint.ps1` と `scripts/test.ps1` があれば `pwsh -NoProfile -File` で実行し、ラッパーも無ければ既存の検証手順に従うか、`references/toolchain.md` に沿って導入を提案します。
