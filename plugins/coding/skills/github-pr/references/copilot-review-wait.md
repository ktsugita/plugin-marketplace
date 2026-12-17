# Copilot のレビューを待つ

PR を作ったあと、Copilot のレビューが届くまで待ちます。Copilot のレビューは、届くまでに数分かかります。また、ドラフトの PR や、Copilot の自動レビューを設定していないリポジトリの PR には、レビューが依頼されません。

## 1. 待つ（すぐ実行）

次のどちらかのスクリプトを一時ファイルに書いて実行します。最長で約 10 分かかるため、バックグラウンドで実行できるときはバックグラウンドで実行し、終わるのを待ちます。

- bash を直接使えるとき（Linux、macOS、Windows の Git Bash）は bash 版を、`bash <ファイル> <owner>/<repo> <番号>` で実行します。
- PowerShell しか使えないときは PowerShell 版を、`pwsh -NoProfile -File <ファイル>.ps1 <owner>/<repo> <番号>` で実行します。Windows の PowerShell から `bash` を呼ぶと、Git Bash ではなく WSL の bash が起動することがあり、そこに `gh` があるとは限らないため、呼びません。

bash 版:

```bash
repo="$1"; pr="$2"
# gh は標準エラーに案内文を毎回出すため、標準エラーは失敗したときだけ出す
err=$(mktemp); trap 'rm -f "$err"' EXIT
fail() { cat "$err" >&2; echo "error: $1 が失敗しました" >&2; echo error; exit 1; }
reviewed() {
  n=$(gh pr view "$pr" -R "$repo" --json reviews \
    --jq '[.reviews[] | select(.author.login == "copilot-pull-request-reviewer")] | length' 2>"$err") || fail "gh pr view"
  [ "$n" -gt 0 ]
}
requested() {
  out=$(gh api "repos/$repo/issues/$pr/timeline?per_page=100" \
    --jq '.[] | select(.event == "review_requested" and .requested_reviewer.login == "Copilot") | .event' 2>"$err") || fail "gh api"
  [ -n "$out" ]
}
while [ "$SECONDS" -lt 600 ]; do
  reviewed && { echo reviewed; exit 0; }
  if [ "$SECONDS" -ge 30 ] && ! requested; then echo not-requested; exit 0; fi
  # レビューが届くか 60 秒たつまで待つ。gh event listen が使えないとき（古い gh、GHES）は 30 秒待つ
  gh event listen --resource "https://github.com/$repo/pull/$pr" \
    --event com.github.pull_request.review.submitted.v1 --timeout 60s >/dev/null 2>&1
  case $? in 0|8) ;; *) sleep 30 ;; esac
done
reviewed && { echo reviewed; exit 0; }
echo timeout; exit 8
```

PowerShell 版（jq の式に `"` を含めると、Windows PowerShell 5.1 では引用符が外れて渡るため、JSON は PowerShell で読みます）:

```powershell
param([string]$Repo, [int]$Pr)
# gh は標準エラーに案内文を毎回出すため、標準エラーは失敗したときだけ出す
$errFile = New-TemporaryFile
# 関数の中の出力は戻り値になるため、Console に直接書く
function Write-WaitError([string]$Command) {
    [Console]::Error.WriteLine((Get-Content $errFile -Raw))
    [Console]::Error.WriteLine("error: $Command が失敗しました"); [Console]::Out.WriteLine('error'); exit 1
}
function Test-Reviewed {
    $json = gh pr view $Pr -R $Repo --json reviews 2>$errFile
    if ($LASTEXITCODE -ne 0) { Write-WaitError 'gh pr view' }
    @(($json | ConvertFrom-Json).reviews | Where-Object { $_.author.login -eq 'copilot-pull-request-reviewer' }).Count -gt 0
}
function Test-Requested {
    $json = gh api "repos/$Repo/issues/$Pr/timeline?per_page=100" 2>$errFile
    if ($LASTEXITCODE -ne 0) { Write-WaitError 'gh api' }
    @(($json | ConvertFrom-Json) | Where-Object { $_.event -eq 'review_requested' -and $_.requested_reviewer.login -eq 'Copilot' }).Count -gt 0
}
try {
    $watch = [Diagnostics.Stopwatch]::StartNew()
    while ($watch.Elapsed.TotalSeconds -lt 600) {
        if (Test-Reviewed) { 'reviewed'; exit 0 }
        if ($watch.Elapsed.TotalSeconds -ge 30 -and -not (Test-Requested)) { 'not-requested'; exit 0 }
        # レビューが届くか 60 秒たつまで待つ。gh event listen が使えないとき（古い gh、GHES）は 30 秒待つ
        gh event listen --resource "https://github.com/$Repo/pull/$Pr" --event com.github.pull_request.review.submitted.v1 --timeout 60s *> $null
        if ($LASTEXITCODE -notin 0, 8) { Start-Sleep -Seconds 30 }
    }
    if (Test-Reviewed) { 'reviewed'; exit 0 }
    'timeout'; exit 8
} catch {
    # gh が見つからないときなど
    [Console]::Error.WriteLine($_); 'error'; exit 1
} finally {
    Remove-Item $errFile -ErrorAction SilentlyContinue
}
```

- 依頼は PR を作った直後に付くので、最初の待ち（約 1 分）のあとで依頼がなければ、届かないと判断します。
- `gh event listen` は、待ち始める前に届いたレビューを知らせません。そのため、待つたびにレビューの有無を読み直します。
- `gh` の失敗（未導入、未ログイン、送り先の誤り）は、レビューがないこととは区別して `error` で終わります。

## 2. 結果ごとの対応

- `reviewed`: `review-response.md` に従って、指摘を集めて一覧にし、直して `commit` します。`push`、返信、Resolve の前で止めて、確認を取ります。未解決のスレッドがなく、レビューの本文にも指摘がなければ、そのことを報告し、マージするかを尋ねます。
- `not-requested`: Copilot のレビューが依頼されていないことを報告し、待つのをやめます。
- `timeout`: 10 分待っても届かなかったことを報告し、待つのをやめます。
- `error`: 失敗したコマンドとエラー文を報告し、待つのをやめます。
