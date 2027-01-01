# 44. The page as an app

The home page was a bookmark among others, and it only told you something
while it was open. Now it can have an icon and a window of its own, and
show a notice with the page closed.

**WHAT HTTPS DECIDES.** A browser lets a page run anything in the
background only on https, or on the computer itself. The house's address
is `http://`. So on this computer everything works; on a phone at home the
icon works and notices in the browser do not. The page says that in the
place you would look for it, and points to ntfy, which has no such rule
(notes/15).

**NO HOME-MADE CERTIFICATE.** The house could make its own and have each
phone trust it. That asks everyone to install something that, leaked,
could pretend to be any site to their phone. An address with a real
certificate, such as a private network like Tailscale gives, is the better
road, and everything here works there as it is.

**THE WORKER KEEPS NOTHING.** Pages like this usually store themselves, to
open with no network. This one would be storing your conversations, on a
device the next person may sign in on. `sw.js` shows notices, presses
their buttons, and when the house can't be reached says so. It holds no
key: a button carries a mark good for that one answer (dvara's note 40).

**AN ICON STARTS SIGNED OUT.** On an iPhone an installed page shares
nothing with Safari, and the owner had no way in but an address with the
key at its end, which an icon has no place to take. So **Running this
house?** on the sign-in page takes that address, pasted. The manifest
doesn't carry the key: anybody on the network can read the manifest.

**SIGNING OUT TURNS NOTICES OFF.** In that browser first, before the
session goes, or the next person there would be shown the last one's. When
the owner signs someone out everywhere, their devices are forgotten in
Dvara too: that button is for a lost phone.

**ASKED FROM THE MENU.** Chrome offers to install a page by itself, over
whatever you are doing. That is held back until **Install as an app** is
pressed.

What was tried: real Chrome on this computer, against a scratch house,
with Google's own push server (dvara's note 91). Chrome's own check found
nothing in the way of installing. Not tried yet: a real iPhone or Android
phone, Firefox, Safari.
