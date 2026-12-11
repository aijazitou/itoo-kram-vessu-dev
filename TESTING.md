# Testing checklist

Run this after every change, before creating a release. Test on a phone-sized screen and a laptop-sized screen. Tick each item or note what failed.

The short list of checks the owner does by hand, on real devices and the real services, is in `MANUAL_TESTS.md`. Use it for periodic checks and before each release, in addition to this list.

## How the checks are run

- **Mandatory.** Every time the code changes (a new feature or a bug fix, however small), the checks in this file must be run in a simulated browser before the change is handed over. Test as much as possible: every item here that can be run, not only the changed area, so nothing existing breaks. Add new checks to this file for every new feature or fix.
- The browser to use is Chromium, driven by Playwright (Python). It is a real browser with real layout, scrolling, tapping and dialogs. Use another simulated browser (jsdom, for example) only if Chromium cannot be started, and say so in the report.
- The owner also does the hand checks in `MANUAL_TESTS.md`. They add to the simulated checks and never replace them.
- Test at two sizes: phone 390 x 800 (with touch) and laptop 1280 x 800.
- GitHub and the Worker are replaced by test copies, so no real commit is made and no real suggestion is sent. The site is served from a local folder with `data/tree.json` loaded from it.
- This can check: layout (no sideways page scroll, what scrolls inside which box, whether a button is on screen), scrolling inside windows, menus for visitor, member and admin, forms and their refusals, what is sent to GitHub and to the Worker (one commit per save, nothing sent by a member to GitHub), and screenshots to look at.
- This cannot check: the real GitHub and Cloudflare services, a real phone's touch behaviour and browser bars, fonts (the sandbox cannot load Google Fonts, so the "failed to load resource" font error is ignored), and anything that depends on how it looks to the owner. Those are in `MANUAL_TESTS.md`.
- For a bug fix, also run the new test against the old files. It must fail there and pass on the fix.
- When reporting, list what was checked and, separately, what could not be checked.
- The saved test scripts are in `tools/tests/`: `pt.py` (shared toolkit), `t_reg.py` (regression checks), `t_review.py` (review window checks) and `run_all.py` (runs both). Run them from the repository folder with `python tools/tests/run_all.py`. Screenshots go to `tools/tests/output/`, which `.gitignore` leaves out.
- One-time setup: `pip install playwright`, then `playwright install chromium`.
- Every new feature or fix adds its checks to these scripts (or a new `t_*.py` file listed in `run_all.py`), so the next run covers it.

## Opening the site

- [ ] `index.html` shows the welcome page with the centred "View the family tree" button above the "Help us complete the tree" box.
- [ ] The button opens `tree.html`.
- [ ] `tree.html` opens straight on Mugi Itoo's page.
- [ ] The leaf button returns to Mugi Itoo. On a phone the list button shows everyone.
- [ ] "About this site" in the menu returns to the welcome page.
- [ ] The browser console shows no errors.

## Phone layout (about 375 px wide)

- [ ] The page fits the screen width. It cannot be dragged sideways.
- [ ] Only the family tree box scrolls sideways, and it starts centred on the person.
- [ ] Long names wrap and do not widen the page.
- [ ] The bio is as wide as the screen and wraps. It does not scroll sideways, and only the tree box does.
- [ ] Buttons are easy to tap.

## Laptop layout (about 1280 px wide)

- [ ] The list of everyone is on the left, the person on the right.
- [ ] The header is compact. The photo does not fill the screen.
- [ ] The tree and the bio use the full width.

## Person page

- [ ] Order is: search bar (list), photo and name, family tree, About with the bio, then the Edit button below the bio. Nothing else.
- [ ] There is no facts block (birthplace, died, spouse, children), no lists of spouse, parents, brothers and sisters or sons and daughters, no legends, and no Living or Passed away text.
- [ ] A grey dot shows on a person who has passed away, a green dot on a living person. No death year, birth year or birthplace is shown.
- [ ] Parents, brothers and sisters, spouses and children appear in the tree. Tapping anyone opens their page.
- [ ] A spouse sits in a gold frame with "Husband" or "Wife", and never looks like a sibling.
- [ ] A person with two spouses shows "First wife" and "Second wife" (try Ismail Itoo or Karim Itoo).
- [ ] Half brothers and half sisters are labelled.
- [ ] The line to the children starts under the selected person and spouse (try Muzaffar Rasool Itoo, and a person at each end of a long siblings row), also after turning the phone.
- [ ] A visitor sees no Edit button. The admin and a signed-in member see it.
- [ ] The Edit button opens a menu with exactly: Edit details, Add spouse (or Add another spouse), Add son or daughter.
- [ ] The list has no "+ Add a person" button.

## Privacy rules

- [ ] No birth year and no age appear anywhere (header, facts, list, tree, forms for picking people).
- [ ] The death year is not shown anywhere (it is only in the Edit form).
- [ ] Search the page text for the original program's name. It must not appear.
- [ ] The surname appears only as "Itoo" in names and bios. Search the data file for "Yetoo", "Yatoo" and "Eatoo"; none must be found.

## Editing

- [ ] Add a son or daughter from the Edit menu, then delete them as admin.
- [ ] Add a spouse and a son or daughter from the Edit menu. Links are correct on both people.
- [ ] The Edit form shows birthplace, work and year and place of death.
- [ ] Edit a person's details, bio and year of birth. The year of birth is saved but not shown.
- [ ] Add a photo. It appears everywhere that person appears. Remove the photo and the placeholder returns.
- [ ] Saving with an empty name is refused with a clear message.
- [ ] Saving with an empty year of birth is refused, for a new person and for an edit. The message says the year is never shown and an approximate year is fine.
- [ ] The form field is labelled "Year of birth (required)" and has the same explanation under it.
- [ ] A year that is not four digits, or is in the future, is refused.
- [ ] Editing an older person with no year asks for one before saving.
- [ ] A year of death earlier than the year of birth is refused.

## Visitor and admin (needs the site on its web address)

- [ ] As a visitor (not signed in): no "+ Add a person", "Edit details" or "+ Add" buttons are visible, and the menu shows exactly: Member sign-in, Admin sign-in, About this site.
- [ ] A wrong token in "Admin sign-in" is refused with a clear message.
- [ ] A correct token signs in. The Add and Edit buttons appear.
- [ ] Saving a change shows "Saved to the family tree on GitHub" and creates a commit that changes `data/tree.json`.
- [ ] After about two minutes, a different phone (visitor) shows the change.
- [ ] Turn off the internet, save a change: a clear error appears, and the next change retries.
- [ ] "Sign out of admin" hides the edit buttons again.
- [ ] The token is not present in any repository file.
- [ ] The ADMIN_KEY is not present in any repository file.

## Suggestions and approval (needs the Worker set up)

- [ ] A visitor sees "Member sign-in" and no add or edit buttons.
- [ ] A wrong member code is refused with a clear message.
- [ ] A member's suggestion with no year of birth is refused in the form and nothing is sent.
- [ ] Approving a suggestion that has no year of birth is refused and the suggestion stays in the list.
- [ ] A suggestion sent without a year of birth is also refused by the Worker itself (not only by the form), for a new person and for an edit.
- [ ] A correct code signs the member in and shows the add and edit buttons. There is no Delete button, no photo buttons, and the Save button says "Send for approval".
- [ ] A new person with no connection is refused in the form.
- [ ] After a member sends a suggestion, the tree is unchanged and no commit appears on GitHub.
- [ ] As admin, the menu button shows a dot and "Review suggestions (N)".
- [ ] Each card says who sent it and what would change. No birth year is shown.
- [ ] A suggestion with a very long bio: the list scrolls inside the "Suggestions waiting" window, on a phone and on a laptop. The page behind does not move.
- [ ] Reject and Approve stay visible at the bottom of the window while the card is on screen. With two or more cards, the last card's buttons are reachable by scrolling to the end.
- [ ] A changed bio shows "Suggested" (new text) first, then "Current", with no arrow. A changed short field (name, place, work) still shows "old → new".
- [ ] Approve adds or edits the person, creates one commit to `data/tree.json`, and the card disappears.
- [ ] Reject removes the card and changes nothing.
- [ ] "Member codes" can create, copy and remove a code. A removed code stops working.
- [ ] If saving to GitHub fails during approval, the suggestion stays in the list.
- [ ] With `WORKER_URL` empty, the site works as before and shows no member options.

## Delete rule

- [ ] As admin, Delete asks for confirmation. Cancel keeps the person.
- [ ] Deleting a person whose children all have another parent works. The children stay, linked to the other parent only.
- [ ] Deleting a person who is the only parent of a child is refused. The message names the children.
- [ ] After deleting those children, the parent can be deleted.
- [ ] A deleted spouse disappears from the other spouse's page. There are no broken links anywhere.
- [ ] Each delete makes one commit. There is no restore option anywhere.
- [ ] A visitor and a member see no Delete button.

## Search and link people

- [ ] Edit menu, Add spouse: a search box opens. The list has only people of the other gender and hides the person, their ancestors, descendants, brothers, sisters and current spouses.
- [ ] Each row says "Son of …" or "Daughter of …". No birth year or place is shown.
- [ ] Typing part of a name, or part of a father's name, narrows the list.
- [ ] Tapping a person links them at once, with no name or year asked. The tree shows them. One commit is made.
- [ ] Picking someone who already has a spouse (or for a person who has one) asks first. Cancel keeps the list open and changes nothing. "Yes, add" adds an additional spouse ("Second wife").
- [ ] "+ Add '<name>' as a new person" (spouse) opens the form with the name filled in and the gender chosen. There is no Spouses list and no Father or Mother field. A year of birth is required.
- [ ] Edit menu, Add son or daughter: a new child gets this person and this person's spouse as parents. With two spouses it asks who the other parent is ("Not listed" is an option). With no spouse the child has one parent. Works from a father and from a mother.
- [ ] A child older than the parent is refused with the dates message (no years shown). The same year is allowed. A missing year skips the check.
- [ ] The son or daughter list offers children who have only a father (or only a mother) when this person is that parent's spouse. Choosing one links this person as the missing parent. A woman who is not yet the father's spouse sees no one.
- [ ] There is no "Add parent" and no "Add brother or sister" anywhere.
- [ ] Edit form: Father, Mother and Spouses are tap-to-choose boxes with × to remove. With the father chosen, only his spouses are offered as mother, and the other way round. With neither chosen, all people of the right gender are offered. Saving keeps the links on both people.
- [ ] Saving two parents who are not husband and wife is refused. An existing person whose parents are already married can still be edited.
- [ ] Editing a person so that a parent becomes younger than a child is refused. An older entry that already breaks the rule can still be edited for other fields.
- [ ] As a member: the same Edit menu and search box work. A new child or spouse and a link are sent as suggestions, the tree and GitHub are unchanged, and the Review screen shows a clear card.
- [ ] Approve applies a link or a new person and makes one commit. A link to a deleted person, or to a mother who is not the father's spouse, is refused and the card explains why.
- [ ] An old "add a parent" suggestion shows "Can't be approved" and can only be rejected.

- [ ] Add son or daughter: ticking several existing children, or Select all, then "Add N children" links them all. Admin: one commit. Member: one suggestion per child. A refused child means none is added.
- [ ] If a member's send fails part way, the message says how many were sent and only the rest stay ticked.

## Connection rule

- [ ] A new person with no father, mother or spouse is refused with the message about son or daughter or spouse.
- [ ] Adding a son or daughter, or a spouse, from the Edit menu saves without extra steps.
- [ ] There is no way to add a new father or mother.
- [ ] Editing a person and removing all their links is refused, unless they have children.
- [ ] With `SHOW_RESET_TOOLS` set to `true`, after "Start an empty tree" the list shows "+ Add the first person" and it works without a connection. Set it back to `false` afterwards.

## Masked features

- [ ] The menu does not show "Start an empty tree" or "Restore the original family".
- [ ] As admin, the menu order is: Review suggestions, Member codes, Download a backup file, Load a backup file, (Use changes saved in this browser, if present), Suggestions key, Sign out of admin, About this site.
- [ ] As a signed-in member, the menu shows exactly: Sign out, About this site.
- [ ] Visitors and members see no backup download or load.
- [ ] "About this site" is a blue underlined link, last, above the grey note.
- [ ] The last line of the menu says "Version " and the current number (for example "Version 2.5.1"). Visitors, members and the admin all see it, on a phone and a laptop. It is small grey text, below "About this site", and does not change which buttons are shown.

## Data and backup

- [ ] The list shows the same number of people as `data/tree.json` and loads from `data/tree.json`.
- [ ] "Download a backup file" works.
- [ ] "Load a backup file" restores the tree from that file.
- [ ] Reloading the page keeps saved changes (they come from `data/tree.json`).

## Dev and live copies

Run this before copying from dev to live. The steps are in `DEPLOY.md`. `python tools/make_live.py --check <folder>` does the value and secret checks for you.

- [ ] `python tools/make_live.py` (dry run) lists the 5 value changes and the colour change in `tree.html` and `index.html`, says "All checks passed on the live files" and writes nothing.
- [ ] After `--write`, `live-build/` holds exactly `tree.html`, `style.css`, `index.html` and `worker/worker.js`.
- [ ] `python tools/make_live.py --check <live repository folder>` says OK before pushing the live repository.
- [ ] The same `--check` run on the dev folder fails and lists the dev values (proof that the check works).

- [ ] Only `tree.html`, `style.css`, `index.html` and `worker/worker.js` are copied. `data/tree.json` is not copied.
- [ ] In the files for the live repository, `REPO.repo` is `itoo-kram-vessu` and `WORKER_URL` is `https://itoo-suggestions.nvr4getmi.workers.dev/` (no "dev" in either).
- [ ] In the files for the live repository, `TOKEN_KEY`, `KEY_KEY` and `MEMBER_KEY` are `itoo-admin-token`, `itoo-admin-key` and `itoo-member` (no "dev").
- [ ] The dev site is blue. The live files have no dev colour (no `dev-colour` block, no `#1F66B0`) and the live site shows the autumn colours.
- [ ] No token, ADMIN_KEY or member code is in any file.
- [ ] If `worker/worker.js` changed, it has been pasted into the live Worker in Cloudflare and deployed before the live site is pushed.
- [ ] On the dev site: a save makes one commit in `itoo-kram-vessu-dev` and none in `itoo-kram-vessu`.
- [ ] On the dev site: a member code made on the dev Worker is refused on the live site, and the other way round.
- [ ] Signing in as admin on dev does not sign you out of the live site (the storage names differ).

## Before a release

- [ ] Everything above passes.
- [ ] `PROJECT_RULES.md` is up to date.
- [ ] `CHANGELOG.md` has an entry for the version.
- [ ] The number in `const VERSION` in `tree.html` is the same as the release version and the newest entry in `CHANGELOG.md`.
- [ ] The checks in "Dev and live copies" pass.
- [ ] The hand checks in `MANUAL_TESTS.md` pass.
