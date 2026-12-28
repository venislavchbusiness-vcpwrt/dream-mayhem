#!/bin/sh
# Puts what is here now on a page of its own, next to the live game, so it can be played before it goes live. The live game is not touched.
# sh dev/trial.sh "what is new"   ->   https://venislavchbusiness-vcpwrt.github.io/dream-mayhem/test/      sh dev/publish.sh takes the test page away again
set -e; cd "$(dirname "$0")/.."; msg=${1:?say in a few words what is new}
python3 dev/build.py /tmp/trial.html
t=$(mktemp -d); git fetch -q --depth 1 origin gh-pages
git worktree add -q --detach "$t" FETCH_HEAD; trap 'git worktree remove --force "$t"' EXIT
rm -rf "$t/test"; mkdir "$t/test"; cp /tmp/trial.html "$t/test/index.html"; cp -r icon.png icon-180.png icon-192.png icon-round.png app.webmanifest card.jpg img snd "$t/test/"
cd "$t"; git add -A test; git diff --cached --quiet || git commit -qm "Test page: $msg"; git push -q origin HEAD:gh-pages; echo "test page up in a few minutes"
