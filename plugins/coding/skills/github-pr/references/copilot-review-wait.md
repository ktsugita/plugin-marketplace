# Copilot のレビューを待つ

PR を作ったあと、Copilot のレビューが届くまで待ちます。Copilot のレビューは、届くまでに数分かかります。また、ドラフトの PR や、Copilot の自動レビューを設定していないリポジトリの PR には、レビューが依頼されません。

## 1. 待つ（すぐ実行）

次のスクリプトを一時ファイルに書き、`bash <ファイル> <owner>/<repo> <番号>` で実行します。最長で約 10 分かかるため、バックグラウンドで実行できるときはバックグラウンドで実行し、終わるのを待ちます。

```bash
repo="$1"; pr="$2"
reviewed() {
  gh pr view "$pr" -R "$repo" --json reviews \
    --jq '.reviews[] | select(.author.login == "copilot-pull-request-reviewer") | .state' | grep -q .
}
requested() {
  gh api --paginate "repos/$repo/issues/$pr/timeline" \
    --jq '.[] | select(.event == "review_requested" and .requested_reviewer.login == "Copilot") | .event' | grep -q .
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

- 依頼は PR を作った直後に付くので、最初の待ち（約 1 分）のあとで依頼がなければ、届かないと判断します。
- `gh event listen` は、待ち始める前に届いたレビューを知らせません。そのため、待つたびにレビューの有無を読み直します。

## 2. 結果ごとの対応

- `reviewed`: `review-response.md` に従って、指摘を集めて一覧にし、直して `commit` します。`push`、返信、Resolve の前で止めて、確認を取ります。未解決のスレッドがなく、レビューの本文にも指摘がなければ、そのことを報告し、マージするかを尋ねます。
- `not-requested`: Copilot のレビューが依頼されていないことを報告し、待つのをやめます。
- `timeout`: 10 分待っても届かなかったことを報告し、待つのをやめます。
