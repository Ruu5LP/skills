---
name: commenting-pull-request-files
description: GitHub PR の変更ファイル全体に、ファイルごとの変更説明やレビューコメントを1件ずつ付ける。
---

# PR のファイル単位コメント

「ファイルごとにコメント」は Files changed のファイル全体へのコメントとして扱う。行指定のレビューコメントや Conversation への投稿は、それぞれを指定されたときに使う。

1. PR の差分と対象範囲を確認し、対象ファイルごとに実際の変更と理由を短く書く。差分にないファイルも含める必要がある場合は投稿前に確認する。
2. `path`（PR 差分上のリポジトリ相対パス）と `body`（コメント本文）を持つ JSON オブジェクトを、1ファイルにつき1つ用意して配列にする。
3. 対象と本文を示して投稿の確認を得たら、`bash <このSkillのディレクトリ>/scripts/post-file-comments.sh OWNER/REPO PR番号 < comments.json` を実行する。依存は GitHub に認証済みの `gh` と `jq`。スクリプトが返す対象ファイルと投稿リンクを報告する。
4. 途中で停止した場合は GitHub 上の投稿済みコメントを照合し、残りだけを対象にする。

API の仕様は [GitHub Docs](https://docs.github.com/en/rest/pulls/comments#create-a-review-comment-for-a-pull-request) を参照。
