#!/usr/bin/env bash
# Open (or update) the pull request for a workflow's snapshot branch.
# Usage: scripts/open_pr.sh BRANCH TITLE BODY_FILE
# Needs GH_TOKEN with pull-requests: write, and the repository setting
# "Allow GitHub Actions to create and approve pull requests".
set -euo pipefail
branch="$1"; title="$2"; body="$3"
existing=$(gh pr list --head "$branch" --state open --json number --jq '.[0].number // empty')
if [ -n "$existing" ]; then
  gh pr edit "$existing" --title "$title" --body-file "$body"
  url=$(gh pr view "$existing" --json url --jq .url)
else
  url=$(gh pr create --base main --head "$branch" --title "$title" --body-file "$body")
fi
echo "::notice title=Pull request::$url"
echo "Pull request: $url" >> "$GITHUB_STEP_SUMMARY"
