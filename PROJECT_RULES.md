# Project rules: Qom-i-ITOO Vessu family tree

These rules apply to every change. When the owner gives a new rule, add it once, in the file where it belongs.

Rules about people (adding, linking, years, deleting, names) are in `RULES_PEOPLE.md`. Rules about saving, the admin, and suggestions from members and guests are in `RULES_SAVING.md`. Read them when the change touches that area. Tests are in `TESTING.md`.

## Purpose

Family tree of the Itoo Kram of village Vessu, Qazigund, Anantnag, J&K, India. For members of the Itoo clan only.

## Files

- `index.html`: welcome page. A large, centred "View the family tree" button, then "Save as an app" (replaced by the "Help us complete the tree" box once installed), then the maintainer line. The button is visible on big phones without scrolling.
- `tree.html`: the family tree (person pages, editing, menu). It contains no family data.
- `install.js`, `manifest.webmanifest`, `icons/` (`icon-192.png`, `icon-512.png`, `apple-touch-icon.png`): "Save as an app". Icon: white “ITOO”, blue on dev (`icons/`), orange on live (`icons/live/`, placed by `make_live.py`).
- `style.css`: styling for `tree.html`.
- `icons/share.jpg`: the picture shown when a link is shared (1200 x 630). It shows no names of people.
- `data/tree.json`: the family data, the single source of truth.
- `worker/worker.js`: the Cloudflare Worker that holds suggestions. Setup is in `worker/SETUP.md`.
- No build step. The site must be opened from a web address (GitHub Pages), not as a file, because it loads `data/tree.json`.

## Design

- Phone first. It must also work on laptops.
- Colours follow Kashmir chinar leaves in autumn: bright orange-red header, warm pale page, golden accents. Do not make the header dark.
- Fonts: Bricolage Grotesque (headings) and Figtree (text).
- Placeholder portraits are the plain standard silhouette: one male (blue), one female (pink with a soft hair outline). No faces, no hairstyles, no ring or dashed line around the picture.
- Living people have a green dot. People who have passed away have a grey dot and a faded portrait.

## Layout

- Phone: the whole page must fit the screen width. Only the family tree box may scroll sideways. The bio is as wide as the screen and wraps; it never scrolls sideways.
- Laptop: the list of everyone stays on the left. The header is compact and left-aligned. The tree and the bio use the full width.

## Person page

- Top to bottom: the photo and name, the family tree (no heading above it), "About" with the bio, then three full-width buttons one under the other, in this order: "Family quiz" (gold, for everyone, opens the quiz), "Share on WhatsApp" (green, for everyone; it sends only the name and the page link) and "Edit" (see below). Nothing else: no facts block, no lists of relatives, no legends, no "Living" or "Passed away" text. A grey dot on the photo shows a person who has passed away.
- The "About" heading and the "no bio" message use the person's full name.
- Parents, brothers and sisters, spouses and sons and daughters are shown only in the family tree, each person tappable: parents above, brothers and sisters beside, children below.
- A spouse is in a gold couple frame with a deeper gold tile and a thick gold line. Parents are in the same frame. A single spouse, the father and the mother have no label. Brothers, sisters and children are plain white tiles with no frame. Grey lines mean brothers, sisters and children. Gold means husband and wife.
- More than one spouse is labelled "First wife", "Second wife" and so on. Half brothers and half sisters are labelled "Half-brother" and "Half-sister".
- The Edit button is shown to everyone (visitors, members and the admin) when suggestions are switched on (`WORKER_URL` is set). A visitor who is not signed in is a guest. Guests and members send suggestions for the admin to approve; only the admin changes the tree. It opens a menu with exactly: Edit details, Add spouse (or Add another spouse), Add offspring. There are no other add options on the site.
- The edit window can be moved by dragging its title bar. It is a modal dialog, so it stays above the page and above its pickers, and the title bar can't leave the screen. It opens in its usual place every time. Its backdrop is lighter than other windows so the page behind stays readable.
- The edit window closes only with Save (Send for approval), Cancel or Delete. A tap outside it or the Esc key never closes it, so typed text is not lost. The pickers opened from it still close with a tap outside.
- Admin sign-in, Member sign-in, Member codes, “How are we related?” and the Family quiz also do not close on a tap outside (they hold typed text, a choice or a round in progress); only their × and Cancel buttons close them. The menu, the Edit menu, pickers and the other windows close on a tap outside.
- Birthplace, work and place of death are not stored. Use the bio.

## Behaviour and menu

- The home page is Mugi Itoo (person p109), until someone chooses who they are (below). Then the site opens on that person and the leaf button goes to them. Mugi Itoo is always first in the list of everyone (the search icon on phones), so the menu has no "Go to Mugi Itoo".
- "Who are you?": the first time someone opens the tree without a link, a search box (own name only, never the father's) asks who they are. "Not now" (or closing it) means it is never asked again. A shared link opens the person in the link and the question waits for the next visit without a link. The choice is kept in the browser (`ME_KEY`, built from `MEMBER_KEY`, so dev and live stay apart). A signed-in member's choice is also kept in the Worker with their code (it survives a code reset) and the member's saved choice wins on sign-in. The person's own page is not marked. A saved person who is no longer in the tree is ignored. On phones the person page has no search bar: a search icon (magnifying glass) in the top bar opens the list of everyone with the search box at the top, ready to type. On laptops the list and its search box are always on the left.
- In the list of everyone, a grey line under each name shows the first that applies: "Parents: Father and Mother" (both known), "Parent: Name" (one known), "Husband: Name" or "Wife: Name" (several spouses are separated by commas). Nothing is shown if none is known. It is shown to everyone and holds no years. The admin's years stay below it.
- The family tree box scrolls sideways so that the opened person is in the middle (as far as the row allows). A person at either end of a long row of brothers and sisters sits at that edge.
- The menu has an "About this site" link back to `index.html`. It is always the last item, above the grey note, and stays a blue underlined link.
- The menu ends with a small grey line "Version X.Y.Z", shown to everyone, below "About this site". The number is `const VERSION` in `tree.html`, set by hand at every release and the same on dev and live. It is not part of the five dev/live values.
- "Save as an app" is first in the menu, hidden once installed.
- A guest is asked for their name the first time they send a suggestion. The name is remembered in that browser and used for every later suggestion without asking. "Change my name (name)" in the menu changes it (shown only to a guest with a saved name, after "Find myself"). The admin sees it as "Guest: name". Guests have no sign-in, no "My changes" and no history.
- The menu is kept short. Related items sit in groups that open when tapped (Manage and Backup, below). "Sign in" is one item shown to anyone not signed in: when suggestions are on it asks "Member or Admin?" and opens the matching box; when `WORKER_URL` is empty it goes straight to the admin box.
- Menu order. Visitor: Save as an app, Sign in, How are we related?, Family quiz, Recently added people, Find myself, About this site. A guest with a saved name also has Change my name (name), after Find myself. Signed-in member: Save as an app, My changes, How are we related?, Family quiz, Recently added people, Find myself, Sign out, About this site. Admin: Save as an app, Review suggestions, Manage, Backup, How are we related?, Family quiz, What’s new, Recently added people, Find myself, Sign out of admin, About this site. Sign out is always just before About this site. "Find myself" shows the chosen name in brackets and opens the same search box, with "Forget my choice".
- Manage (admin, when suggestions are on) holds Approved suggestions, Member codes and Suggestions key. Backup (admin) holds Download a backup file, Load a backup file and "Use changes saved in this browser" (only when present), and the reset tools when `SHOW_RESET_TOOLS` is `true`. Review suggestions stays outside the groups, with its count, because the admin has to act on it.
- "Recently added people" (menu item and window title) is for everyone. It lists people added in the last 30 days (at most 50), newest first. Each row shows the name, "Son of …" or similar, and "Added today", "Added yesterday" or "Added N days ago". Tapping a row opens the person. The dot on the menu button and on the menu item shows while the list holds someone the browser has not seen, and goes when the list is opened. The admin does not get a dot for people they add themselves. People in that list also have a small "New" tag after their name in the list of everyone (not in the family tree and not on the person page). The data is the `added` date of each person (see `RULES_PEOPLE.md`).
- "What’s new" is for the admin only (visitors and members do not see it or its dot). It shows the last three releases that have something for the admin. Notes are in `NEWS` in `tree.html`: plain words, only changes people would notice. A note shows only when `VERSION` reaches its number. A dot shows until it is opened.
- "Family quiz" is for everyone (visitors, members and the admin) and sends nothing anywhere: each round is built in the browser from the tree as it is at that moment, so a renamed or added person shows at once in the next round. A round is five questions. Everyone a question is about has their parents listed under it (people with no parents recorded are not asked about, and there are no "who is the father or mother" questions). Each question has four answers A to D and exactly one right. After each answer the page shows right or wrong (a tick or a cross as well as the colour), the right letter and a one-line reason. At the end: the score, a "Share score on WhatsApp" button (score and link only; the answers stay on screen), "Play again", every question with the right answer, the player's wrong choice, and the people counted, each with parentage, a streak (days in a row, ended by a missed day) and the best score. The streak, best score and the last 300 questions asked are kept in the browser only (`QUIZ_KEY`, built from `MEMBER_KEY`, so dev and live stay apart). A new round leaves out the last 300 questions (`QUIZ_MEMORY`); a question is "remembered" when it is shown, so closing half way still counts. If the tree is too small for that, the rules are relaxed step by step so a round is still made; with fewer than 3 possible questions a plain message is shown.
  - Question rules. A question is made only when its answer is certain: every wrong answer is checked with the same relation code as "How are we related?", so exactly one answer is right. Wrong people are of the same sex and about the same generation as the right one. No two answers can be mixed up: first names must differ and not be nearly the same (Mohd and Mohammad, Gh and Ghulam, Ab and Abdul, Ah and Ahmad count as the same), and two Kashmiri words or meanings are never offered together if they are alike or one is inside the other. A person whose full name appears twice in the tree, "Name not known" and names still to be confirmed are never used as a subject or an answer. A stepchild is never offered as a wrong son or daughter. No years, ages or places are ever in a question, answer or explanation (visitors must not learn them). The "Parents: …" grey line under a question helps to tell people apart, but it is left out when it would give the answer away (father, mother) and husband or wife is never shown.
  - Variety. In one round: nobody is the subject twice, at most two questions of one kind, at least 4 are about who is related to whom, and at most 2 each about counting, Kashmiri words and the shape of the tree. The right answer is at a random letter.
  - Kinds of question: who is a father, mother, brother, sister, son, daughter, grandfather, grandmother, father’s or mother’s brother or sister, first cousin, nephew or niece, grandchild, husband or wife of someone, someone’s father’s or mother’s father; "What is A to B?" (the answers are Kashmiri words); what a Kashmiri word means and the word for a meaning; how many people have a name as a middle or first name (that spelling only), how many children, sons, daughters, brothers, sisters or wives someone has, how many people, women or men are in the tree; who has the most children; which generation someone is in (Mugi Itoo is generation 1); who is at the top of the tree; which of four is not a son or daughter of someone. The Kashmiri words come from the list in `RULES_PEOPLE.md` (`QZ_WORDS` in `tree.html`).
- "Daily quiz": today's list of players (Top 10 and "See all players") is shown only after the person has played that day's quiz, the admin included. Yesterday's winner is shown before and after.
- "How are we related?" is for everyone. The answer and the step list show the Kashmiri word first with the English in brackets (list in `RULES_PEOPLE.md`); a relation with no Kashmiri word shows the English only. It names blood relations (up to any cousin degree), husband and wife, relations through one marriage (cousins in different generations are "one generation apart", never "removed"), and otherwise shows the chain of links. No years are shown there. A “Swap” button between its two search boxes switches the two people. Its two search boxes match the person's own name only (never the father, husband or wife); the grey line under each result still shows “Son of …” or “Wife of …” to tell people apart.
- Backup download and load are for the admin only, inside the Backup group.
- "Start an empty tree" and "Restore the original family" are hidden, so members cannot wipe or reset the tree. The code is kept: `SHOW_RESET_TOOLS` set to `true` in `tree.html` shows them again.

## Privacy

- Years of birth and death are shown only to the admin (person page, list and review screen; never in the family tree). Visitors and members never see them. Age is never shown.
- Do not mention the program the tree was originally made in, anywhere in the site, data or documents.
- Unknown names appear as "Name not known".
- The repository and site are public, so anyone with the link can read `data/tree.json` and these documents. The site is meant for the Itoo clan only.
- Restricting access (private repository and Cloudflare Access) is on hold by the owner's decision, not dropped. Revisit it before adding sensitive details or before many people use the site. Until then, add nothing the owner would not be comfortable having public.
- Do not copy the family data elsewhere without the owner's consent.
- Anyone with the link can send a suggestion as a guest. Nothing enters the tree until the admin approves it, and guest suggestions are limited (see `RULES_SAVING.md`).

## Writing

- Plain, short sentences. Sentence case. Buttons say what they do.

## Versioning

- Versions look like `v1.2.0`. A new feature raises the middle number and resets the last to 0. A fix raises the last number. A major redesign raises the first number.
- Commit as often as needed. Create a release only when a feature is finished and the tests pass.
- Release title: `v1.2.0: Short feature name`. Release label: None.
- Update `CHANGELOG.md` with each release, and set `const VERSION` in `tree.html` to the same number. Add the release’s plain note to `NEWS` if people would notice the change. Until a release, changes are listed under "Unreleased".
- Releases, rollback and copying dev to live are in `DEPLOY.md`.

## Repositories and secrets

- Build and test in `itoo-kram-vessu-dev` first. `itoo-kram-vessu` receives only finished, tested code (see `DEPLOY.md`).
- Never write a token, `ADMIN_KEY` or member code in any file.
- Do not push `data/tree.json` from the computer, and pull before every push. The admin's saves go straight to GitHub.

## Process for every change

1. Read this file and `CONTEXT.md`, the rules file for the area you change, and `TESTING.md`.
2. Make the change.
3. Run ALL the tests (`python tools/tests/run_all.py`), not only those for the new feature. This is mandatory for every code change, however small. Add the new feature's checks to the tests. Report what was checked, and list separately what could not be checked and needs the owner's hand checks in `MANUAL_TESTS.md`.
4. Add any new rule to the right rules file. Update `CONTEXT.md`, keeping it to the current state and open items. Remove what is finished.
5. Update `CHANGELOG.md`.
6. The change is made and tested in the dev repository. For a release, build and check the live files as described in `DEPLOY.md`.
7. The owner commits, pushes and creates the release.
