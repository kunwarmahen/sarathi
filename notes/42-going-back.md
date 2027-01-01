# 42. Going back

A bad update used to mean finding the good commit in each project,
checking it out, and building for minutes while the house was broken.
`sarathi image` already kept the image it replaced. `sarathi rollback`
now uses it, and takes as long as a restart.

**IT SWAPS, AND DELETES NOTHING.** The two images trade names. The same
command goes forward again, and a build made after going back keeps the
good image as the one before it.

**ONLY THE IMAGE GOES BACK.** `sarathi.toml`, conversations and every
program's files stay. So does the `sarathi` command, which runs from its
checkout and writes the units: if it has learned to pass a program a new
option, the older program may refuse to start. Check says so, and
`sarathi rollback` again undoes it. Going back further than one image is
git's job: check out the commits, then `sarathi image`.

**MEMORY'S TABLES ARE THE EXCEPTION.** Smritikosh brings its tables up to
its own code each time it starts. An older one finds a step it has never
heard of and stops. `rollback` compares the two images' commits, and when
the newer one added a step it names it and changes nothing. `--anyway`
goes back without memory.

**CHECK KEEPS SAYING IT.** A house left on an old image is easy to
forget, so the line stays amber until you go forward or build again. It
has no Rebuild button while the code is still what the bad image was
built from: that would only bring the bad image back.

## The home page's server

The first day of this also broke Check for an hour. The home page's
server runs from the checkout and loads some of its code only when
needed, so the one started before the change met half of it and answered
500.

**`up` RESTARTS IT WHEN SARATHI'S CODE IS NEWER THAN IT IS.** By the
files' times, so an edit not yet committed counts too.

**AND `up` OUTLIVES IT.** The page's own Rebuild button runs `up`.
systemd stops everything a service started along with it, so that `up`
would have stopped itself halfway, with the page down. The unit says
`KillMode=process` now: only the server stops.
