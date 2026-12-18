#!/usr/bin/env bash
# Publish release assets to the GitHub repository's Release for a tag.
#
#   tools/publish-release.sh [--draft] [--notes-file FILE] <tag> <file>...
#
# Finds the release for <tag> (creating it if missing, and folding away a duplicate if two runs
# for one tag race) and uploads every file, replacing an existing asset of the same name. Runs
# on GitHub's Linux, Windows and macOS runners (bash, curl, jq).
#
# Environment:
#   GH_TOKEN  token with Contents: write on the repository (the workflow's github.token)
#   GH_REPO   owner/name, default connerglover/<repo name>
set -euo pipefail

draft=false notes=""
while [ $# -gt 0 ]; do
  case "$1" in
    --draft) draft=true; shift ;;
    --notes-file) notes=$(cat "$2"); shift 2 ;;
    *) break ;;
  esac
done
tag=${1:?usage: publish-release.sh [--draft] <tag> <file>...}; shift
[ $# -gt 0 ] || { echo "no files to publish" >&2; exit 2; }
for f in "$@"; do [ -s "$f" ] || { echo "missing or empty: $f" >&2; exit 2; }; done

name=$(basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")
GH_REPO=${GH_REPO:-connerglover/$name}
body=$(jq -n --arg t "$tag" --argjson d "$draft" --arg n "$notes" '{tag_name:$t,name:$t,draft:$d,body:$n}')

# --- GitHub ------------------------------------------------------------------
github() {
  local api="https://api.github.com/repos/$GH_REPO" auth="Authorization: Bearer $GH_TOKEN" id
  local h=(-H "$auth" -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28')
  # GitHub's release list lags a few seconds behind a create (drafts are not found by
  # tag at all), so look again before creating, and fold away a duplicate afterwards.
  find_ids() { curl -fsS "${h[@]}" "$api/releases?per_page=100" | jq -r --arg t "$tag" '[.[]|select(.tag_name==$t)|.id]|sort|.[]'; }
  id=$(find_ids | head -1)
  for _ in 1 2 3; do [ -n "$id" ] && break; sleep 3; id=$(find_ids | head -1); done
  if [ -z "$id" ]; then
    local mine; mine=$(curl -fsS -X POST "${h[@]}" -d "$body" "$api/releases" | jq -r .id)
    echo "GitHub: created release $tag (#$mine)"
    sleep 5; id=$(find_ids | head -1); id=${id:-$mine}
    if [ "$id" != "$mine" ]; then
      curl -fsS -X DELETE "${h[@]}" "$api/releases/$mine" >/dev/null
      echo "GitHub: another run created #$id first; removed the duplicate #$mine"
    fi
  fi
  for f in "$@"; do
    local base; base=$(basename "$f")
    for old in $(curl -fsS "${h[@]}" "$api/releases/$id/assets?per_page=100" | jq -r --arg n "$base" '.[]|select(.name==$n)|.id'); do
      curl -fsS -X DELETE "${h[@]}" "$api/releases/assets/$old" >/dev/null
    done
    curl -fsS -X POST "${h[@]}" -H 'Content-Type: application/octet-stream' --data-binary "@$f" \
      "https://uploads.github.com/repos/$GH_REPO/releases/$id/assets?name=$(jq -rn --arg n "$base" '$n|@uri')" >/dev/null
    echo "GitHub: uploaded $base"
  done
}

[ -n "${GH_TOKEN:-}" ] || { echo "GH_TOKEN is not set: nothing published" >&2; exit 1; }
github "$@"
