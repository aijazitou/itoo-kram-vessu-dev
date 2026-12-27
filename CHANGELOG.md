# Changelog

All notable changes are listed here, newest first.

## Unreleased

## v2.16.0: Owner and admins sign in with Google. The owner adds and removes admins (27 December 2026)

- Family tree kept in the database (D1). Needs the new Worker; admin needs both the token and the suggestions key. data/tree.json is no longer updated by saves.

- Photos are saved as files in `photos/` instead of inside `data/tree.json`.
- Moved the Daily quiz code from `tree.html` to `quiz.js`. Nothing should look or behave differently.
- Fixed: `tools/build_worker.py` copied page code into `worker/worker.js`, which broke the Daily quiz. It now stops without writing if that happens.
- Worker: rebuilt, so it includes the adoption changes. Redeploy it.
- Tests: `t_daily.mjs`, `t_me.py`, `t_new.py` and `t_concurrency.py` added to `run_all.py`. Fixed the outdated menu check in `t_new.py`. `TESTING.md` updated.
- Adoption is recorded for each parent. A parent's Edit window lists their children with a tick for those adopted.
- Adopted brothers and sisters with the same parents and birth parents are shown together.
- Older adoption entries are converted on load.
- Tidied styles: moved them from `tree.html` to `style.css` and removed unused ones. Nothing should look different.

## v2.16.0: Safer links, adoption and divorce (26 December 2026)

- New: "Adopted" checkbox in Edit (admin only), also for children whose birth parents are not in the tree. Father and Mother are then labelled "Adoptive father" and "Adoptive mother"; birth parents are optional.
- Changed: "Divorced" is now a checkbox under each spouse (no more "Undo").
- Changed: a link can't be removed if anyone would lose their connection to Mugi Itoo. Nobody who has parents can be left with none. Couples with children can't be unlinked (divorce is still allowed).
- Changed: a person with children can't be deleted until the children are, and a delete can't leave anyone unconnected.
- Removed: the Family quiz (menu, person page and window).
- Changed: menu items alternate between two soft tints, and the Daily quiz button on a person's page is full width.
- Changed: Daily quiz answers now show how people are related, and name the people behind a number.
- Changed: in the Daily quiz, today's list of players (Top 10 and "See all players") is shown only after you have played. Yesterday's winner is still shown before.
- Worker: rebuild with `tools/build_worker.py` and redeploy.

## v2.15.0: Daily quiz (24 December 2026)

- Changed: in the Daily quiz leaderboard, first place has a gold row and a cup, second silver and third bronze with medals (not for 0 out of 5). Your own row has an orange bar and a "You" tag.
- Changed: the Daily quiz asks only about the player's part of the family (the great-grandparent, all descendants and their husbands and wives), and says so before starting. The Family quiz still covers the whole tree. Redeploy the Worker.
- Fixed: `tools/make_live.py` stopped because `worker/worker.js` held the dev browser key names. It now changes them to the live names there too.
- New: "Daily quiz", in the menu and on each person's page (when the Worker is set up). Five questions in 1 minute, one try a day, the same player name tied to one phone. A new quiz starts at 8:00 AM India time. Only living people in the tree can play; a signed-in member can move their name to a new phone, and the admin can release a name. It shows your score, time, rank and answers, the top 10 (and all players) and yesterday's winner. Ranking is by score, then by the shortest time, then by who started first.
- Worker: needs a D1 database bound as `DB` and the variable `TREE_URL`. The question maker in `worker.js` is built from `tree.html` by `tools/build_worker.py`. Deploy the Worker before pushing the site.
- Changed: on a person's page, Daily quiz (left) and Family quiz (right) are side by side. Daily quiz is chinar colour.
- Fixed: the Daily quiz leaderboard showed two numbers on each row, and ran the name, score and time together.
- Changed: the Daily quiz time is now measured on the player's phone, from the questions showing to the fifth answer. The Worker accepts it only between 2 seconds and its own measurement.

## v2.14.0: Shorter quiz, adoption and divorce (22 December 2026)

- Changed: the Family quiz has five questions, lists the parents of everyone asked about, and ends with all answers (with parentage) on screen. WhatsApp shares the score only. Worker unchanged.
- Changed: the tree no longer shows the "Father", "Mother", "Husband" and "Wife" labels. "First wife", "Second wife" and so on are still shown.
- Changed: divorce is now marked once on the couple (Edit, "Divorced"), not on each child. Former spouses are hidden from each other's pages.
- Changed: adoption. In Edit, Father and Mother are now always the birth parents, and the admin adds the adoptive father and mother below them. The "Birth parents" box is now on the left, the adoptive parents on the right. Stored data is unchanged.
- New: adoption. In Edit, the admin can add an optional birth father and birth mother. The person's page shows them in a "Birth parents" box beside the parents; their pages show the child with the tag "Birth child", and the adoptive parents' pages with "Adopted child". Close family by birth can't be linked as spouses. Worker unchanged.
- An adopted person's page shows no brothers or sisters; a child of divorced parents shows only those with the same two parents. Open a parent to see the others.
- Every search box now matches only the person's own name, not the father's.
- New: a child of divorced parents can have both listed (admin: Edit, tick "Father and mother are divorced"). The child's page shows both without the gold frame, neither parent's page shows the other, and "How are we related?" never links them through the child. Worker unchanged.

## v2.13.0: Family quiz (20 December 2026)

- New: "Family quiz" in the menu, for everyone. Ten questions about the family, four answers each (A to D) and one right answer. After each answer it shows right or wrong and why, and at the end the score, a "Share on WhatsApp" button, "Play again" and the questions you missed. A streak (days in a row) and your best score are kept in your browser. Questions are made from the tree, so a renamed or added person shows in the next round, and the last 300 questions asked are left out so they do not come back soon. Kinds of question: who is someone’s father, mother, brother, sister, son, daughter, grandfather, Petir, Pof, Maam, Maas, cousin, nephew or niece, grandchild or husband or wife; what someone is to someone (the answers are Kashmiri words); what a Kashmiri word means; how many people have a name as a middle or first name; how many children, sons, daughters, brothers, sisters or wives someone has; how many people are in the tree; who has the most children; which generation someone is in; who is at the top of the tree; which of four is not a son or daughter of someone. Answers that could be mixed up (the same or similar first names, two people with the same full name, Kashmiri words that look alike) are never offered together. No years or ages are ever shown. Nothing is sent to the Worker: it is unchanged. The rules are in `PROJECT_RULES.md`.
- New: a "Family quiz" button on every person's page, under the bio. The three buttons are now in this order: Family quiz, Share on WhatsApp, Edit (before: Edit, then Share on WhatsApp). The quiz is also still in the menu.
- Tests: new `t_quiz.py` (added to `run_all.py`). The menu checks in the tests that list the menu (`t_reg.py`, `t_me.py`, `t_new.py`, `t_news.py`, `t_history.py`, `t_links.py`) need "Family quiz" added after "How are we related?". Tests that look at the person page order (`t_reg.py`, `t_share.py`, `t_app.py`) need the new button order.
- New: a “Swap” button in “How are we related?” that switches the first and second person. The answer updates at once.
- Fixed: in “How are we related?”, typing a name matched the person's own name and also their husband, wife, father or children (for example a wife appeared when her husband was typed). It now matches the person's own name only.
- Changed: a tap outside Admin sign-in, Member sign-in, Member codes and “How are we related?” no longer closes them, so typed text or a choice is not lost by accident. Their × and Cancel buttons still close them. The menu, Edit menu, pickers, Review, My changes and the two lists still close on a tap outside.
- New: Kashmiri names in “How are we related?”. The answer shows the Kashmiri word first and the English in brackets, for example “Petir (father’s brother)”, “Pitur Boi (first cousin, father’s brother’s son)” or “Hehribab (wife’s father)”. The step words under the answer too (“Mol (Father)”). Where there is no Kashmiri word (for example second cousins, great-grandchildren, a co-wife) the English is shown as before. The list of words is in `RULES_PEOPLE.md`. The Worker is unchanged.
- Tests: new `t_kinship.py` (every word, in a made-up family). `t_related.py` follows the new wording.
- Changed: a shorter menu. "Member sign-in" and "Admin sign-in" are now one "Sign in" (it asks "Member or Admin?"). For the admin, Approved suggestions, Member codes and Suggestions key are inside "Manage", and the backup items are inside "Backup". Tap a group to open it. "Sign out" is now just before "About this site" for everyone.
- Changed: "What’s new" is now for the admin only.
- Changed: "New in the tree" is now called "Recently added people".
- Removed: "Go to Mugi Itoo" from the menu. He is first in the list of everyone.
- Removed: the rule that the surname must be spelled "Itoo". Any spelling is allowed. The check is gone from `t_data.py` and `t_reg.py`.
- Tests: menu checks in `t_reg.py`, `t_me.py`, `t_new.py`, `t_news.py`, `t_history.py` and `t_links.py` follow the new menu. `pt.py` has a new helper, `open_group`. The Worker is unchanged.

## v2.11.0: New in the tree (18 December 2026)

- New: the edit window can be moved. Drag its title bar (mouse or finger) to see the page behind it, for example a parent's details. It always stays on top of the page, and the title bar can't be dragged off the screen. It opens in its usual place each time. The grey layer behind it is lighter so the page stays readable. The Worker is unchanged.
- Fixed: the edit window (Edit details, Add spouse, Add offspring) no longer closes when you tap outside it or press Esc, so typed text is not lost by accident. It closes only with Save (or Send for approval), Cancel or Delete. Other windows still close with a tap outside. The Worker is unchanged.
- New: "New in the tree". Every person added from now on gets the day they were added (`added`, for example `2026-12-18`), whether the admin adds them or approves a suggestion. Edits and links never change it, and people already in the tree have no date. New menu item "New in the tree" lists everyone added in the last 30 days (at most 50), newest first, with who they are related to and "Added 3 days ago". A dot shows on the menu button until the list is opened, and comes back when someone new is added. People added in the last 30 days have a small "New" tag in the list of everyone. The Worker is unchanged.
- Tests: new `t_new.py`. Menu checks in `t_reg.py` now include "New in the tree".
- New: "Who are you?". The first time someone opens the tree without a link, a search box asks who they are, with a "Not now" button. Once chosen, the tree opens on their page and the leaf button goes to them. New menu items: "Find myself" (change or forget the choice) and "Go to Mugi Itoo" (shown once someone has chosen). Someone who opens a shared link sees that person first, and is asked the next time. The choice is kept in the browser. A member's choice is also kept with their code, so it follows them to other devices, and on sign-in the member's saved choice wins. The Worker (`worker/worker.js`) changed: update it in Cloudflare before pushing the site.
- Tests: new `t_me.py`. `pt.py` gets `me=` (the test browser has already answered by default) and the Worker test copy knows `/me`. Menu checks in `t_reg.py` now include "Find myself".
- Fixed: when choosing a spouse, typing a name also showed people whose father had that name. The spouse search now matches only the person's own name. Other lists are unchanged.
- Fixed: saving from two devices could lose people. A page that was opened before another device saved would write its old copy over the file. Now each save checks the file on GitHub first. Changes made on another device are kept and added to the page. If the same person was changed on both devices, or a link points to someone who was deleted, nothing is saved and the admin is told to reload. A save that would remove more than half of the people is stopped. An admin page left open updates itself when it is used again, if nothing is waiting to be saved. The Worker is unchanged.
- Tests: new `t_concurrency.py`.
- Years of birth and death are no longer shown in the family tree, not even to the admin. They stay on the person page, the list and the review screen for the admin.
- Tighter top of the person page on phones: a smaller photo and less space around it and the name, so more of the family tree, with the children, is visible. The “Family tree” heading above the tree is removed.

## v2.10.0: Edit without signing in (15 December 2026)

- Guests can suggest changes. Anyone can now use Edit (edit details, add spouse, add offspring) with no sign-in. They give their name once (kept in the browser; “Change my name” in the menu changes it), and the suggestion waits for the admin like a member’s. Members keep their code, sign-in and “My changes”. Guests have no history.
- The Review screen marks them “Guest: name”. Guest suggestions are limited: 30 a day per device, 150 a day in total, 150 waiting. The Worker (`worker/worker.js`) changed: update it in Cloudflare before pushing the site.
- On phones, the search bar is gone from the person page. The top bar now has a search icon (magnifying glass) where the list icon was. Tap it to open the list with the search box at the top, ready to type.
- The list of everyone now shows a grey line under each name: “Parents: Father and Mother”, or “Parent: Name” if only one is known, or else “Husband: Name” or “Wife: Name”. It is shown to everyone, with no years.
- Less empty space under the person’s name on the person page, on phones and laptops.
- Fixed: with many brothers and sisters, the family tree showed the left-most one. It now scrolls to the person who was opened.
- Fixed: on phones the photo on the person page filled the width of the screen. It is now a small circle again, so the family tree shows higher up.
- Home screen icon is now a white “ITOO”: blue on dev, chinar orange on live. Live icons are kept in `icons/live/`; `make_live.py` puts them in `icons/` on live.
- The dev app uses blue for its opening colour.

## v2.9.0: Save as an app (14 December 2026)

- New "Save as an app" button on the welcome page and at the top of the menu. New files: `install.js`, `manifest.webmanifest`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`.
- Once installed, the welcome page shows "Help us complete the tree" again.
- All windows scroll. "Add a member" stays at the bottom of Member codes. "My changes" has a fixed height.
- "Add son or daughter" is now "Add offspring".
- Birthplace, work and place of death are removed. They leave `data/tree.json` at the next admin save.
- Years of birth and death show to the admin only. Visitors and members no longer see "Died [year]" in the list.
- `share.jpg` and the three icons are in the new `icons/` folder. `make_live.py` copies them, `install.js` and `manifest.webmanifest`.
- Tests: new `t_app.py`; `t_history.py` added to `run_all.py`.
- The Worker is unchanged.

## v2.8.0: How are we related and sharing (13 December 2026)

- Menu: new "How are we related?" for everyone. Pick two people to see the relation and the chain, and share it on WhatsApp.
- Shared links now show a picture and short text. New file `share.jpg`; `make_live.py` copies it.
- Person page: new "Share on WhatsApp" button for everyone. It sends the name and a link to that page.
- Menu: new "What’s new" screen with plain notes for the last releases, for each kind of user. A dot shows until it is opened. The Worker is unchanged.

## v2.7.0: Approved history and member codes (12 December 2026)

- Admin: new "Approved suggestions" screen with each member's total, titles and approval dates.
- An edit in the history names the changed fields. Tap an entry to see the old and new values (admin, and the member who made it). Years are never kept.
- The Edit menu and the Edit details form now use the person's full name.
- Members: new "My changes" menu item with their own total and list.
- Member codes: new "Reset code" button. The history follows the member.
- Only approvals made from now on are recorded. The Worker (`worker/worker.js`) changed: update it in Cloudflare before pushing the site.

## v2.6.0: Add several children at once (12 December 2026)

- Add son or daughter: tick several existing children (or Select all) and add them in one step. The admin gets one commit. A member sends one suggestion for each child. The Worker is unchanged.
- The "About" heading and the empty-bio message now use the full name (for example "About Gh. Nabi Itoo"), not just the first word.
- Tests: new `t_data.py` (checks of `data/tree.json`), `t_children.py` and `t_links.py`. Three checks in `t_reg.py` that could never fail now test something real, and the member suggestion test keeps the person's own year.
- Rules split into `PROJECT_RULES.md` (core, always read), `RULES_PEOPLE.md` and `RULES_SAVING.md`, with duplicates removed. `TESTING.md` is shorter: it lists what each test script covers instead of repeating every check. `run_all.py --verbose` lists every check.
- Removed styles from `style.css` that the person page stopped using in v2.4.0. Nothing looks different.
- Documents trimmed and brought up to date. Dev and live details moved to the new `DEPLOY.md`.
- The test scripts belong in `tools/tests/`. Added `.gitignore` so `live-build/` and test screenshots are not committed.

## v2.5.1: Review screen scrolls (9 December 2026)

- Fixed: on the "Suggestions waiting" screen a long suggestion could not be scrolled, so Reject and Approve were out of reach, on phones and laptops. The list now scrolls inside the window.
- Reject and Approve stay at the bottom of the window while you read a card, so they are always in reach.
- A changed bio is now shown as "Suggested" (the new text) first, then "Current" (the text in the tree now), with no arrow. Short fields such as name or place still show "old → new".
- Version number in the menu is now "Version 2.5.1".

## v2.5.0: Version number in the menu (9 December 2026)

- The menu now ends with the version, for example "Version 2.5.0". Everyone sees it: visitors, members and the admin. It is the same on the dev and live sites.
- The number is set in one place, `const VERSION` in `tree.html`, and is changed by hand at every release.
- New `MANUAL_TESTS.md`: a short list of hand checks for periodic testing and before a release. `TESTING.md` points to it.
- Adoption (planned as v2.5.0) moves to a later version.

## v2.4.1: Menu tidy-up and tree line fix (8 December 2026)

- Fixed: the line to the children now starts under the selected person and spouse, not under the middle of the brothers and sisters.
- Download a backup file is now for the admin only.
- New menu order. "About this site" is always last.
- Signed-in members no longer see Admin sign-in.
- The member menu button "Sign out of member" is now "Sign out". The admin button is unchanged.
- Moved "View the family tree" above "Help us complete the tree" on `index.html` and tightened vertical spacing so the button is visible on big phones while keeping "The family tree is created and maintained by Aijaz Itoo." at the bottom and leaving "Help us complete the tree" unchanged.

## v2.4.0: Simpler person page, parents linked and never added

- The person page now shows only the search bar, the photo and name, the family tree, the bio and an Edit button below the bio. The facts block, the lists of spouse, parents, brothers and sisters and sons and daughters, the legends and the Living or Passed away text are gone. The grey dot stays.
- The Edit button opens a small menu: Edit details, Add spouse, Add son or daughter. Members and the admin see it, visitors do not.
- There is no way to add a parent any more. A father or mother can only be linked from people already in the tree, and the mother must already be the father's spouse. "Add brother or sister" and the "+ Add a person" button are removed: everyone is added as a son or daughter, or as a spouse.
- A son or daughter can be added to a father or to a mother. The list can also link a child who is missing a parent.
- Year of death, birthplace and work are no longer shown. They are in the Edit form only.
- The Worker (`worker/worker.js`) refuses new people with no parent or spouse. Update it in Cloudflare before pushing the site.

## v2.3.0: Search and link people

- The Add spouse, parent, brother or sister, and son or daughter buttons now open a search box. Pick someone already in the tree, and they are linked at once with no name asked. Or add a new person, with the typed name filled in.
- Each person in the list shows "Son of …" or "Daughter of …". Typing matches part of a name and the father's name.
- Spouse list hides close family and people of the same gender. Parent list shows the right gender and avoids loops.
- A question box asks "Are they married?" when a parent is added to a child who has another parent, and asks before adding an additional spouse.
- A parent can't be younger than their child (same year is allowed, missing years are skipped).
- The Edit form uses the same search box for Father, Mother and Spouses.
- Members can link people too. The link is sent as a suggestion and the admin approves it. The Worker (`worker/worker.js`) has a new "link" kind and must be updated in Cloudflare before the site is pushed.
- Adoption is not included. It will be added separately.

## v2.2.0: Year of birth and delete rule

- All spellings of the surname are now "Itoo" in `data/tree.json` (62 words changed in 59 names and 2 bios, all "Yetoo"), done with `tools/rename_surname.py`, which shows a dry run first, keeps a backup and keeps the file's line endings.
- The Worker (`worker/worker.js`) now refuses a suggestion with no year of birth. The new version must be pasted into Cloudflare.
- Year of birth is now compulsory when adding or editing a person, including in member suggestions and when approving them. The form explains that it is never shown and that an approximate year is fine.
- A person can't be deleted while a child has no other parent. The message names the children, who must be deleted first. The delete confirmation now says it can't be undone.
- New `CONTEXT.md` keeps the running state, decisions and discussion log of the project.
- 126 more people added from manuscript pages 4 and 5, with notes, places and family links.

## v2.1.0: Member suggestions

- Family members with a personal code can suggest new people and edits of details. Nothing appears in the tree until the admin approves it.
- New "Review suggestions" and "Member codes" screens for the admin.
- A small Cloudflare Worker (`worker/worker.js`) stores waiting suggestions. Free plans only. Setup steps are in `worker/SETUP.md`.
- Photos are not accepted in suggestions.

## v2.0.0: Saved family data

- New people must be connected to someone already in the tree (a parent, spouse or child). The form refuses to save otherwise, and an existing person can't be left with no connection.
- The family data now lives in `data/tree.json`. The admin signs in with a GitHub token and every save is committed to that file. Visitors can read but not edit.
- "Start an empty tree" and "Restore the original family" are hidden from the menu. The code is kept behind a switch.

## v1.1.0: Family tree launch

- Welcome page with a "View the family tree" button.
- Family tree of 110 people across 9 generations, with places, work and bios.
- Person pages with a visual tree of parents, brothers and sisters, spouses and children, plus tappable lists.
- More than one spouse supported, with a clear couple frame and labels.
- Living and passed-away markers, with placeholder portraits.
- Add and edit people, photos, bios and family links. Backup download and load.
- Phone first layout, with a two-column laptop layout.
- Birth year and age are stored for ordering but never shown.