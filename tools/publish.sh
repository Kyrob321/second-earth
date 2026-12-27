#!/bin/bash
# Puts the saved (committed) game folder on the NEWEST link: https://kyrob321.github.io/second-earth/latest/
# The main link, https://kyrob321.github.io/second-earth/ , stays the version tagged public-v1.1 (the Dec 26 game with the phone memory fix).
set -e; cd "$(dirname "$0")/.."
git fetch -q origin gh-pages
# Browsers keep files for ten minutes, so each version's code also gets its own folder and the page points at it: old and new never mix.
# The version before stays too, for anyone whose browser still holds the last page.
V=v-$(git log -1 --format=%h); S=$(git rev-parse HEAD:game/src)
O=$(git show FETCH_HEAD:latest/index.html | grep -o "v-[0-9a-f]*/main.js" | cut -d/ -f1 || true)
P=$([ -z "$O" ] || [ "$O" = "$V" ] || git ls-tree FETCH_HEAD:latest "$O")
N=$(git show HEAD:game/index.html | grep -c "m.src='src/main.js'" || true); [ "$N" = 1 ] || { echo "index.html does not load src/main.js the usual way: nothing published"; exit 1; }
I=$(git show HEAD:game/index.html | sed "s#m.src='src/main.js'#m.src='$V/main.js'#" | git hash-object -w --stdin)
G=$( (git ls-tree HEAD:game | grep -v "$(printf '\tindex.html$')"; printf '100644 blob %s\tindex.html\n040000 tree %s\t%s\n' "$I" "$S" "$V"; [ -z "$P" ] || echo "$P") | git mktree)
# the main link is left exactly as it is on gh-pages (the version tagged public-v1.1)
T=$( (git ls-tree FETCH_HEAD | grep -v "$(printf '\tlatest$')"; printf '040000 tree %s\tlatest\n' "$G") | git mktree)
C=$(git commit-tree "$T" -p FETCH_HEAD -m "Newest link: $(git log -1 --format=%h)")
git push -q origin "$C:refs/heads/gh-pages"; echo "Published. The newest link updates in a minute or two."
