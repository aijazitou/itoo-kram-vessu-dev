# Project context

This file is the project's memory. Update it after every discussion, so we do not need to go back through old chats. Rules that were agreed also go in `PROJECT_RULES.md`. Newest entries are at the bottom of the log.

## Current state (6 December 2026)

- Released: v2.1.0 (member suggestions). Built and tested, waiting for the owner's hand checks and release: v2.2.0 (year of birth, delete rule, surname, Worker year check), v2.3.0 (search and link people) and v2.4.0 (simpler person page, parents linked and never added). The changelog assumes they are released in that order. If v2.2.0 or v2.3.0 were never released separately, tell me and I will merge the entries.
- The live data had 255 people when last uploaded (`data/tree.json`, surname already "Itoo"). 176 have no year of birth; each is asked for one when edited. 123 have only a father listed.
- Root: Mugi Itoo (p109). 223 people descend from him and 30 more are spouses who married in. Two entries are outside that: Ahmad Bhat (p95) and a second "Ahad Bhat" (ahad-bhat-otje). See "Open questions".
- Adoption is deliberately not built. A person has at most two parents. The owner will ask for it separately.

## Decisions made

- Delete exists for the admin only (button inside the edit form). It stays as it is. Members cannot delete. No restore: deleted is deleted. A confirmation message is enough.
- Children stay if at least one parent remains. If the person is the only parent of a child, the children must be deleted first.
- Adding a spouse from existing members already works (dropdown in the form). It stays as it is.
- Year of birth is compulsory for add and edit, for admin and for member suggestions. It is never shown. If unknown, enter an approximate year.
- Every feature needs the full `TESTING.md` run, not only the new feature's checks. Anything that could not be checked automatically is listed for the owner to test by hand.
- `CONTEXT.md` is updated with everything we discuss.

## Open questions

- Deleting a person can leave a spouse with no connection (for example a wife with no parents and no children listed). Should that be blocked, as the connection rule does for edits? Not decided, so not built.
- Suli (Sultan Ahmad) and five children are held back until confirmed.
- Manuscript pages 1 to 3 are still to be added.
- Names have not been standardised yet (page 5 draft sheet "Names to standardise").
- `README.md` says to keep the repository private. `PROJECT_RULES.md` says privacy is on hold and the repository is public. These disagree; owner to decide which is right.
- Privacy (private repository and Cloudflare Access) is on hold.

## Discussion log

### 5 December 2026

- Asked for: `CONTEXT.md`; rule that every change updates `PROJECT_RULES.md` and that all features are re-tested; three features (delete a member, compulsory year of birth, add a spouse from existing members).
- Found: delete and the existing-member spouse picker already exist, so they were left alone.
- Built: compulsory year of birth (form, save function, approval), and the sole-parent delete block (button and delete function).
- Tested with a scripted browser simulation (jsdom, GitHub and Worker mocked): 47 checks passed, covering the new rules and the existing behaviour (boot, every person page, privacy of the birth year, edits, connection rule, visitor and member limits, approval, spouse picker, spouse labels).
- Not tested here, for the owner to check by hand on a phone and a laptop: the look of the form message and the layout on a phone, the real GitHub save and commit, the real Worker, the confirm and alert dialogs in a real browser, the test lines in `TESTING.md` for phone and laptop layout.
- Release: not created. Suggested version v2.2.0 when the owner has run the hand checks.

### 5 December 2026 (later)

- Owner reported that a member could add a person without a year of birth. The copy of `tree.html` uploaded was still the old one, so the fix had not been deployed. Added a second check in `sendProposal`. 48 checks pass. Owner to deploy the new `tree.html` and check that the label says "Year of birth (required)".
- Owner approved changing all spellings of the surname (Yetoo, Yatoo, Eatoo) to "Itoo". The live `data/tree.json` (236 people) was not uploaded, so the change is NOT yet applied. Wrote `tools/rename_surname.py` (dry run by default, backup on apply). Tested on a copy of the 110-person data.
- The older 110-person data had only "Yetoo" (about 70 names) and "Itoo". "Yatoo" and "Eatoo" are expected in the 126 people from pages 4 and 5.

### 5 December 2026 (evening)

- Owner downloaded the project files from GitHub and uploaded them. `tree.html`, the rules, the testing checklist, the changelog, `CONTEXT.md` and the rename script match what was tested, so the fix is deployed.
- The upload had no `data/` or `worker/` folder, only the older 110-person backups. Owner to download `data/tree.json` and `worker/worker.js` from GitHub (Raw) so the surname rename and the Worker check can be done.

### 5 December 2026 (night)

- Owner uploaded `data/tree.json` (255 people), `worker/worker.js` and `worker/SETUP.md`.
- Surname: dry run, then applied. 62 words changed in 61 fields (59 names and 2 bios), all "Yetoo". The one remaining "yetoo" is an internal person ID, left alone on purpose. Checked: same number of people, links, years and photos untouched, only the surname differs, Windows line endings kept, no broken links. The script was improved to keep line endings.
- Worker: added the compulsory year of birth for add and edit. 16 Worker checks passed with a mock storage. Not tested against the real Cloudflare Worker.
- Full site run against the real renamed data: 48 of 48 passed.
- To do by the owner: push `data/tree.json` to GitHub; paste the new `worker/worker.js` into Cloudflare and deploy; then test by hand (see below).
- Hand tests: as a member on a phone, add a person without a year (refused, message shown); with a year (arrives in Review suggestions); approve it; check the home page still opens on Mugi Itoo; check the list shows 255 people (256 after the test person, delete it afterwards if you like).

### 5 December 2026 (spouse and parent picking)

- Owner reported: "Add a spouse" and "Add a parent" always ask for a name, even when the person is picked from the tree using the list at the bottom of the form. Wanted: one name box with a drop-down of people already in the tree, plus an option to add a new name.
- Cause found in the code: both buttons always open the "new person" form. The "Spouses" list at the bottom only adds extra spouses to the new person, so picking someone there still needs a name. This is a gap in the earlier note that "adding a spouse from existing members already works": that was true only for the edit form.
- Decisions (owner's answers):
  - New way of adding: tap "+ Add a spouse" (or parent, brother or sister, son or daughter) and see one search box. Typing shows people already in the tree. Tapping one links them at once, with no form and no name asked. The last item is "+ Add '<typed name>' as a new person", which opens the full form with the name filled in. Search box with a tappable list, not a drop-down. Typing matches any part of the name and also the father's name.
  - Each person in the list shows "Son of …" or "Daughter of …" (no place).
  - Spouse list hides: the person's own parents, children, brothers, sisters, current spouses, and people of the same gender. No warning for cousins (allowed in many cultures).
  - Parent list shows only the right gender (father male, mother female) and hides the person's own children and all descendants (no loops).
  - If the picked spouse already has a spouse: ask, then add as an additional spouse after confirmation.
  - If the child already has two parents, the "Add a parent" button disappears.
  - A parent can't be younger than the child. The check is skipped when either has no year of birth. The message can't show the years.
  - Linking an existing person is allowed without forcing a year of birth.
  - The same search box is also used in the Edit form for Spouses, Father and Mother.
  - The Spouses list is removed from the "Add a spouse" and "Add a parent" forms.
  - The gender in the new person form is chosen automatically.
  - Members: "leave as it is for now" (no change to what members can do).
  - Release: v2.3.0, separate from the year of birth and delete changes (v2.2.0).
- Age rule decided: refuse only when the parent is strictly younger than the child (for example parent 1990, child 1985). The same year is allowed. Skipped when either year is missing.
- Members (changed): members should be able to link a spouse, parents and so on. They submit a suggestion and the admin approves it. This needs a new kind of suggestion in the Worker (a "link"), so the Worker must be updated in Cloudflare again.
- Parent who already has a different spouse: owner noted the child may be from an earlier marriage (for example Ali is Zeba's son from her first husband, and she later married Ghulam). So "is the parent" and "is married to" must be asked separately. Proposal made, waiting for the owner's OK.
- Marriage question for a picked parent: owner agreed. Picking a parent only makes them father or mother. The site asks "Are X and Y married to each other?" only when the child already has the other parent and the two are not already spouses. If either has another spouse, the same box says Yes will add an additional spouse.
- Owner asked for Worker update steps (Worker first in Cloudflare, then the site).
- New concern: a person can have biological parents and also adoptive parents, so more than two parents. Today a person has at most two parents (the site and the Worker both cap it at two). Proposal made: keep `parents` for biological parents and add a separate list for adoptive parents. Questions asked, nothing decided yet.

### 6 December 2026 (built: search and link people, v2.3.0)

- Owner's final answers: marriage question agreed; members can link (suggestion, admin approves); age rule strictly younger only; adoption left out for now ("consider adoption does not exist"); sibling and child pickers accepted as proposed.
- Decisions I made without a direct answer (owner to say if any is wrong):
  - The spouse list also hides all ancestors and descendants, not only parents and children.
  - The parent list also hides the person's brothers, sisters and spouses.
  - A child with no parents gets the person plus the person's spouse if there is exactly one; with several spouses the site asks, with "Not listed" as an option.
  - Picking an existing person adds a "Wife of …" or "Husband of …" line when they have no parents listed.
  - A new person added as a parent: the marriage question is asked before the form opens.
  - The age check only looks at new or changed links.
  - Linking someone who is already the parent is refused.
- Built: search box with tappable list; question boxes; admin one-tap links (one commit each); member "link" suggestions; review card for links; approval re-checks every rule; the Edit form's Father, Mother and Spouses use the search box; Spouses list removed from the "Add a spouse" and "Add a parent" forms.
- Files changed: `tree.html`, `style.css`, `worker/worker.js`, and the four documents.
- Tests (simulated browser, GitHub and Worker mocked, real data of 255 people): 48 older checks, 80 new link checks and 29 Worker checks all passed. Two real bugs were found and fixed by the tests: member links were sent without their type, and linking someone who was already a parent was accepted silently.
- Not tested here (owner to check by hand, phone and laptop): how the search box and question boxes look and scroll on a phone, the keyboard covering the list when the box opens, the real GitHub commits, the real Worker, and the Review screen cards.
- Deploy order: 1) paste the new `worker/worker.js` into Cloudflare (Edit code, Deploy) and open the Worker address to see `{"ok":true}`; 2) push `tree.html` and `style.css` to GitHub; 3) hand-test: as admin link an existing spouse; add a parent and answer the marriage question; as a member send a link and approve it as admin; open the Edit form and choose a father.
- Open questions: none new. Adoption is the next big item.

### 6 December 2026 (new request: simpler person page, parents only linked)

- Owner asked for two changes, and asked me not to assume anything:
  1. Person page: keep only the search bar, photo and name, the sideways family tree, and "About" with the Edit button. Remove the facts block (birthplace, died, spouse, children), the Spouse, Parents, Brothers and sisters and Sons and daughters lists, and the Add buttons from the page. The Add options must be reachable only through the Edit button.
  2. The root (Mugi Itoo) is already in the tree, so everyone else must be a descendant (or a spouse who married in). There must be no option to add a parent. A father or mother can only be linked from people already in the tree, and a mother must first have been added as the spouse of the father. Age rule stays. A spouse can still be added (may be from another family).
- Facts found in the live data (for the questions): Mugi Itoo (p109) has no parents and no spouse. 223 people are his descendants and 30 more are spouses of descendants. Two people are neither: Ahmad Bhat (p95) and Ahad Bhat (ahad-bhat-otje). 123 people have only a father listed (no mother). All 101 people with two parents have parents who are married to each other, so "the mother must be the father's spouse" already matches the data.
- Status: questions asked. Nothing decided or built yet.

### 6 December 2026 (built: v2.4.0)

- Owner's answers: remove the chip under the name (keep the grey dot); birthplace, work and death details only in the Edit form; bio on top and the Edit button below it; no legends; remove the lists of parents, brothers and sisters and sons and daughters; the bio must be full screen width and wrap (only the tree scrolls); Edit opens a small menu (Edit details, Add spouse, Add son or daughter); Edit shown to admin and members only; remove "+ Add a person"; remove "Add brother or sister" (they are added as children of the parents); remove the marriage question; a kid can be added to a father or a mother; a person may have only a mother or only a father; a new spouse's own family can never be added; spouse choices as before (cousins allowed); version v2.4.0; "do what is best" for the other-parent question and the member rules.
- Decisions I made (owner to say if any is wrong):
  - Year of death is no longer shown anywhere (the owner said keep it but do not display it). It is in the Edit form. The rule in `PROJECT_RULES.md` that said the death year is shown has been changed.
  - The father and mother of one person must already be husband and wife. Once one parent is chosen in the Edit form, only that person's spouses are offered for the other. With neither chosen, all people of the right gender are offered. Saving two parents who are not married is refused (only for new or changed links).
  - A son or daughter list also offers existing children who have only one parent, when the person is that parent's spouse. This is how a mother is linked to a child who only has a father.
  - A new child gets this person and this person's spouse; with several spouses the site asks who the other parent is, with "Not listed" as an option.
  - Old pending "add a parent" suggestions cannot be approved; the review card says why and the admin rejects them.
  - Members use the same Edit menu, search box and rules. Their link suggestions no longer carry a marriage flag.
  - "+ Add the first person" appears on the list only when the tree is empty (needs `SHOW_RESET_TOOLS` true).
- Built: new person page, Edit menu, no add-parent or add-sibling, pair rule, updated Worker (refuses new people with no parent or spouse; no `childId`, no `married`), styles, rules, tests and changelog.
- Files changed: `tree.html`, `style.css`, `worker/worker.js`, and the four documents.
- Tests (simulated browser, GitHub and Worker mocked, real data): 48 older checks, 67 new v2.4.0 checks and 31 Worker checks all passed. The old v2.3.0 link checks were replaced because the flows changed.
- Not tested here (owner to check by hand on a phone and a laptop): how the new page looks (nothing is shown below the bio except the Edit button), that the bio never scrolls sideways, the Edit menu and the search box on a phone, real GitHub commits and the real Worker.
- Deploy order: 1) paste the new `worker/worker.js` into Cloudflare (Edit code, Deploy); 2) push `tree.html`, `style.css` and the documents to GitHub; 3) hand-test: open a person, tap Edit, Add son or daughter (new child), Add spouse (existing and new), link a mother to a child, try Father and Mother in Edit details, send and approve a member suggestion.

## Open questions (6 December 2026)

- Data cleanup asked by the owner: "Remove Ahmad Bhat. Make Ahad Bhat son of Karim Itoo." The data is tangled: the real Ahad Bhat is p10 (born 1905, died 1956, wife Mukhti Itoo, five children, bio already says he was adopted by Khadim Ded, wife of Karim Itoo). He is recorded as the child of p95, which was originally just "Bhat" (father, with a wife p96). p95 was later renamed "Ahmad Bhat" (born 1939) and a second, empty "Ahad Bhat" (ahad-bhat-otje, no details) was added above him. Waiting for the owner to say: (1) is p10 the Ahad Bhat who becomes Karim Itoo's son (father only, since adoption is not built)? (2) delete p95 (Ahmad Bhat)? (3) delete the empty duplicate ahad-bhat-otje? Nothing has been changed in the data.

### 6 December 2026 (late): "the site does not load data / the tree is empty"

- Owner reported the site shows no data and an empty tree. Nothing was changed in code.
- Checked: `data/tree.json` as given to the owner is valid and has 255 people; the page loads it and shows everyone in all test runs (48 + 67 + 31 checks). The page shows two different messages: "The family tree could not load" (the data file could not be fetched: opened from a file on the computer, wrong path or offline) and "Your tree is empty. Add the first person to begin" (the file loaded but has no people).
- Waiting for: which message appears, how the site was opened (web address or a file on the computer), and what the web address of `data/tree.json` shows.
- If `data/tree.json` on GitHub was emptied, restore it from the file's History on GitHub, or from the 255-person copy given with v2.2.0.
- Idea if confirmed: make the site refuse to save when the tree is empty or much smaller than the data it loaded, so an empty save can never overwrite the family data.
- Found the cause: the owner uploaded the `data/tree.json` that is on GitHub. Its whole content is the text "{ Incoming branch content, verbatim. }", which is not valid JSON, so the site cannot read it and shows no people. The site never writes text like this. It looks like the leftover of a merge conflict (the file was changed in two places, for example a push from the computer and a save from the site). The family data is not lost: GitHub keeps every earlier version of the file, and a 255-person copy (surname already "Itoo", updated 5 December 2026 18:09) was given with the surname change.
- To avoid it happening again: do not push `data/tree.json` from the computer. The admin's saves go straight to GitHub, so the copy on the computer is always out of date. Pull before every push, and keep `data/tree.json` out of the commits made from the computer (or never edit it locally).

### 6 December 2026 (release)

- Owner said the site is very good and stable and asked for a release name so it can be rolled back.
- Recommendation: one release, tag `v2.4.0`, title `v2.4.0: Simpler person page and linked parents`, label None, created from `main` after the data file is fixed and the hand checks pass. It contains v2.2.0 and v2.3.0 too (never released separately).
- Added a "Releases and rollback" section to `PROJECT_RULES.md`: releases hold code only; roll back the code by copying back only `tree.html`, `style.css`, `index.html` and `worker/worker.js` (never a whole-repository reset); paste the release's `worker.js` into Cloudflare; roll the data back separately from the file's History; download a private backup file before each release.
- Next: adoption (owner will ask separately).

