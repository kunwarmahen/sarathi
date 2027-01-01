# 45. Everything hangs from a line

The home page had grown a view at a time, and looked it: warm paper, a
saffron button, and boxes of the same size for whatever came next. The
programs' pages had each picked a palette of their own, three between
them, and getting from one to another meant going back to a card called
after a Sanskrit word.

**ONE IDEA.** Hindi letters hang from a line. So does everything here.
Each icon is one solid shape under the same bar: Samay's pendulum,
Setu's bridge, whose deck is the line, Dvara's door standing open. Each
view says its name in Hindi and the line over the letters runs on across
the page. It is the font's own line, `.072em` thick and `.541em` over the
baseline in Tiro Devanagari Hindi, so a change of that font means
measuring it again (`.word` in `page.css`).

**THE CHARIOTEER.** Sarathi is Krishna, driving Arjuna's chariot. The
whole scene is on the sign-in page and on a new chat, over the line; it
is one picture that changes its own colours in the dark. It is too much
for a small square, so the icons are Krishna alone, out of the same
picture: with the reins on a phone's home screen, and closer in for a
browser tab. There the band across his brow is filled in, since small it
read as a blindfold. At sixteen pixels he is a shape and a colour, no
more. He has no bar over him: the programs hang from the line, and he
drives.

**BY WHAT IT DOES.** The menu says Schedules, Watches, Accounts, and the
House says it with the program's name under it. You look for the thing
you want to do, and the name is there to be learned. The menu is beside
every view, and along the bottom on a phone. What was under your name
(the pages, Settings, Notices) is in it, and your name keeps what is
yours: Turned down, My accounts, Install, Sign out.

**THE COLOURS.** Jyotir AI's: sandalwood for the menu, white for the
page, saffron for the line and the main button, indigo for the words, a
night sky for dark. Marigold behind words means they need you. Saffron is
too light to read as words, so words and borders use its darker ink
(`--accent-ink`).

**ITS OWN FONTS.** Also Jyotir AI's: Cormorant Garamond for the titles
and Mulish for the words. Neither has Hindi, so the views' names are in
Tiro Devanagari Hindi, cut like a book's letters, and other Hindi is in
Noto Sans. Cormorant is small for its size, so titles in it are set about
a fifth larger. All four are under the Open Font License
(`static/fonts/OFL.txt`) and served from here, so the page still asks
nobody else for anything. A new view's Hindi name needs its letters added
to `tiro-titles.woff2`, which has only the ones in use.

**ONE MENU, AND THE KEYS STAY HERE.** A program's page with this look has
this menu too. It is told two things when it is opened from here: where
this page is, and the menu's words. Its links come back as `#open=vidhi`,
and this page, which has the keys, sends you on (`openAsked` in
`page.js`). Samay has it (its notes/18), Prahari, Vidhi, Setu, Vaani, Sparsh, Dvara and Yantra; `HAS_MENU` names the
programs that do, and those open in the same tab.

**NOT YET.** The other programs' pages keep their old look until each has
this one, and so do their browser tabs; the House shows the new icons
already. They open in tabs of their own.
