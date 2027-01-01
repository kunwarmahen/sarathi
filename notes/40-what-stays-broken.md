# 40. What stays broken

On 31 December 2026 none of the five kept tests had passed the night
before, Yahoo had been signed out for days, and both Gmail sign-ins had
ended. Check showed only the Gmail ones. The morning notice had told of
those once, on the day they ended, and never again.

**THE KEPT TESTS ARE A LINE.** The doctor reads what Yantra wrote about
the last night (`last.json`). A failed test is amber and named by the
question it asks. Another person's is named only by its id. A test
deleted since the run isn't counted. A suite that couldn't run is amber
with why, and so are nights that stopped (no run for three days).

**A SITE THAT SIGNED YOU OUT IS A LINE.** Yahoo is read through a browser,
so there is no sign-in to expire. Its tools do tell Setu when they meet
the sign-in page, and Setu now says so in its status (`signed_out`). It's
amber, not red: nobody notes a visit that went well, so this is when it
was last seen signed out. Connecting again clears it, and so does a week
without it.

**WHAT IS STILL WRONG IS SAID ONCE A WEEK.** The morning notice says each
new thing once. Every seventh day it now also lists what has been wrong
for a week or more, with the days (`news.still`; Samay's note 09 prints
it). Every morning would teach you to skip it.

The days are counted from the first morning with this version: the file
kept before it (`doctor-told.json`) held no dates.
