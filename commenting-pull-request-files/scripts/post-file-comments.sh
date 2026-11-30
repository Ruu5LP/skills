#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 || ! $1 =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ || ! $2 =~ ^[1-9][0-9]*$ ]]; then
    printf '使い方: %s OWNER/REPO PR番号 < comments.json\n' "$0" >&2
    exit 1
fi

endpoint="repos/$1/pulls/$2"
comments=$(jq -ces '
    select(length == 1) | .[0]
    | select(type == "array" and length > 0)
    | select(all(.[]; (.path | type == "string" and test("\\S")) and (.body | type == "string" and test("\\S"))))
    | select((map(.path) | unique | length) == length)
') || {
    printf 'ファイルパスが重複しない、空でない path と body の配列を指定してください。\n' >&2
    exit 1
}

head_sha=$(gh api "$endpoint" --jq '.head.sha')
changed_paths=$(gh api --paginate --slurp "$endpoint/files" | jq -c '[.[][] | .filename]')
missing_paths=$(jq -r --argjson changed "$changed_paths" 'map(.path) - $changed | .[]' <<< "$comments")
if [[ -n $missing_paths ]]; then
    printf 'PR 差分に存在しないファイルがあります。\n%s\n' "$missing_paths" >&2
    exit 1
fi

while IFS= read -r comment; do
    path=$(jq -r '.path' <<< "$comment")
    payload=$(jq -c --arg sha "$head_sha" '{path, body, commit_id: $sha, subject_type: "file"}' <<< "$comment")
    response=$(gh api --method POST "$endpoint/comments" --input - <<< "$payload")
    jq -er --arg path "$path" '
        select(.subject_type == "file" and .path == $path and (.html_url | type == "string" and length > 0))
        | [.path, .html_url] | @tsv
    ' <<< "$response"
done < <(jq -c '.[]' <<< "$comments")
