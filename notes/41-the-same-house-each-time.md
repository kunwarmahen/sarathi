# 41. The same house each time

A rebuild should change what a commit changed, and nothing else. On
1 January 2027 it changed more, in three ways.

**SMRITIKOSH WAS INSTALLED FRESH EACH TIME.** Every other project installs
from its `uv.lock`. Smritikosh's was ignored by git, so the image never
had it and took the newest of everything: 95 of its server's 107 packages
were versions its tests had never run on. The lock is in git now, at the
versions the house was already running, and its tests pass on them.

**uv AND adb WERE WHATEVER WAS NEWEST.** Both are named by version in the
Containerfile, and adb's download is checked against its sum. To move
one, change its line.

**CHROME AND DEBIAN STILL MOVE, ON PURPOSE.** Chrome refuses a profile
written by a newer one, so the image's has to keep up with your desktop's.
Debian's packages are security fixes.

## Old images

`rebuild.sh` used to remove every unnamed image on the computer. That
night there were 581, and 7 were Sarathi's. Now `sarathi image` removes
only images that carry its own label, and keeps the one it replaced as
`localhost/sarathi:previous`.
