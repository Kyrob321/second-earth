#!/bin/bash
# Puts the saved (committed) game folder on the public play link: https://kyrob321.github.io/second-earth/
set -e; cd "$(dirname "$0")/.."
git fetch -q origin gh-pages 2>/dev/null && P="-p FETCH_HEAD" || P=""
C=$(git commit-tree "HEAD:game" $P -m "Play link: $(git log -1 --format=%h)")
git push -q origin "$C:refs/heads/gh-pages"; echo "Published. The link updates in a minute or two."
