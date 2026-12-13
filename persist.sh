#!/usr/bin/env bash
set -euo pipefail
test -f radar-state.json || exit 0
git config user.name 'github-actions[bot]'
git config user.email 'github-actions[bot]@users.noreply.github.com'
git add -f -- radar-state.json
if ! git diff --cached --quiet; then
  git commit -m 'Update radar state [skip ci]' -- radar-state.json
fi
git push origin "HEAD:${GITHUB_REF_NAME}"
