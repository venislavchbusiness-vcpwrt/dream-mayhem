#!/bin/sh
# Builds the game, saves everything to GitHub (branch main) and puts the game itself on the live page (branch gh-pages).
# sh dev/publish.sh "what changed"
set -e; cd "$(dirname "$0")/.."; msg=${1:?say in a few words what changed}
python3 dev/build.py
git config user.name >/dev/null || git config user.name "Dream Mayhem"; git config user.email >/dev/null || git config user.email "noreply@users.noreply.github.com"
git add -A; git diff --cached --quiet || git commit -qm "$msg"; git push origin HEAD:main
t=$(mktemp -d); git fetch -q --depth 1 origin gh-pages
git worktree add -q --detach "$t" FETCH_HEAD; trap 'git worktree remove --force "$t"' EXIT
rm -rf "$t"/*; cp -r index.html icon.png icon-180.png icon-192.png icon-round.png app.webmanifest card.jpg img snd "$t"/; touch "$t/.nojekyll"
cd "$t"; git add -A; if git diff --cached --quiet; then echo "the live page already has this"; else git commit -qm "$msg"; git push -q origin HEAD:gh-pages; echo "live in a few minutes"; fi
