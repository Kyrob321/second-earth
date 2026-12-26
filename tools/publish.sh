#!/bin/bash
# Puts the saved (committed) game folder on the NEWEST link: https://kyrob321.github.io/second-earth/latest/
# The main link, https://kyrob321.github.io/second-earth/ , always stays the version tagged public-v1.
set -e; cd "$(dirname "$0")/.."
git fetch -q origin gh-pages
T=$( (git ls-tree public-v1:game; printf '040000 tree %s\tlatest\n' "$(git rev-parse HEAD:game)") | git mktree)
C=$(git commit-tree "$T" -p FETCH_HEAD -m "Newest link: $(git log -1 --format=%h)")
git push -q origin "$C:refs/heads/gh-pages"; echo "Published. The newest link updates in a minute or two."
