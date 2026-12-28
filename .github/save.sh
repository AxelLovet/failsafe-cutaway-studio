#!/usr/bin/env bash
# Commit what the studio decided (topics, scripts, scenes, states). Never contains keys: only the productions folder is added.
set -euo pipefail
git config user.name studio-bot; git config user.email studio-bot@users.noreply.github.com
git add -A productions; git diff --cached --quiet || git commit -qm "Studio state $(date -u +%F' '%H:%M)"
[ -z "$(git log origin/main..HEAD --oneline)" ] && exit 0
for i in 1 2 3 4 5; do git pull -q --rebase -X theirs origin main && git push -q origin HEAD:main && exit 0; git rebase --abort 2>/dev/null || true; sleep $((i * 5)); done; exit 1
