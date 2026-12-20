#!/usr/bin/env bash
# The Git lesson's commands, in a throwaway home folder
set -euo pipefail
L=$(cd "$(dirname "$0")/../lessons" && pwd)/72-git.md; export HOME=$(mktemp -d) GIT_CONFIG_NOSYSTEM=1; unset XDG_CONFIG_HOME; trap 'rm -rf "$HOME"' EXIT; cd "$HOME"
git config --global user.name "Your Name"; git config --global user.email "your-noreply-address"; git config --global init.defaultBranch main
eval "$(grep '^git config --global alias.publish' "$L")"
mkdir my-site; cd my-site; git init -q; echo one > index.html; git add .; git commit -qm "First"; a=$(git log --oneline | cut -d' ' -f1)
echo two > index.html; git diff | grep -q '^+two'; git restore index.html; [ "$(cat index.html)" = one ]
echo two > index.html; git add .; git commit -qm "Second"; git restore --source=$a index.html; [ "$(cat index.html)" = one ]; git restore index.html
git revert --no-edit $(git log --oneline | head -1 | cut -d' ' -f1) >/dev/null; [ "$(cat index.html)" = one ]
git init -q --bare ../online.git; git remote add origin ../online.git; git push -qu origin main
echo three > index.html; git publish "Add photos" >/dev/null 2>&1; [ "$(git --git-dir=../online.git log -1 --format=%s)" = "Add photos" ]
echo four > index.html; git publish >/dev/null 2>&1; [ "$(git --git-dir=../online.git log -1 --format=%s)" = "Update site" ]; echo "git lesson PASS"
