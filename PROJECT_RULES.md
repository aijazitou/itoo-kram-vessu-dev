# Project rules: Qom-i-ITOO Vessu family tree

These rules apply to every change. Read this file, `CONTEXT.md` and `TESTING.md` before changing anything. When the owner gives a new rule, add it here, once.

## Purpose

Family tree of the Itoo Kram of village Vessu, Qazigund, Anantnag, J&K, India. For members of the Itoo clan only.

## Files

- `index.html`: welcome page. A large, centred "View the family tree" button, then the "Help us complete the tree" box, then the maintainer line. The button is visible on big phones without scrolling.
- `tree.html`: the family tree (person pages, editing, menu). It contains no family data.
- `style.css`: styling for `tree.html`.
- `data/tree.json`: the family data, the single source of truth.
- `worker/worker.js`: the Cloudflare Worker that holds suggestions. Setup is in `worker/SETUP.md`.
- No build step. The site must be opened from a web address (GitHub Pages), not as a file, because it loads `data/tree.json`.

## Design

- Phone first. It must also work on laptops.
- Colours follow Kashmir chinar leaves in autumn: bright orange-red header, warm pale page, golden accents. Do not make the header dark.
- Fonts: Bricolage Grotesque (headings) and Figtree (text).
- Placeholder portraits are the plain standard silhouette: one male (blue), one female (pink with a soft hair outline). No faces, no hairstyles, no ring or dashed line around the picture.
- Living people have a green dot. People who have passed away have a grey dot and a faded portrait.

## Layout rules

- Phone: the whole page must fit the screen width. Only the family tree box may scroll sideways. Nothing else may make the page wider. The bio is as wide as the screen and wraps; it never scrolls sideways.
- Person page, top to bottom: the search bar (the list on phones), the photo and name, the family tree, "About" with the bio, then the Edit button below the bio. Nothing else. There is no facts block, no lists of spouse, parents, brothers and sisters or sons and daughters, no legends, and no "Living" or "Passed away" text. A grey dot on the photo shows a person who has passed away.
- Laptop: the list of everyone stays on the left. The header is compact and left-aligned. The tree and the bio use the full width.

## Person page rules

- Parents, brothers and sisters, spouses and sons and daughters are shown only in the family tree, each person tappable. The tree shows parents above, brothers and sisters beside, children below.
- A spouse is shown inside a gold couple frame with a "Husband" or "Wife" label, a deeper gold tile and a thick gold line. Parents are in the same frame labelled "Father" and "Mother". Brothers, sisters and children are plain white tiles with no frame.
- Grey lines mean brothers, sisters and children only. Gold means husband and wife.
- A person can have more than one spouse, shown as "First wife", "Second wife" and so on.
- Half brothers and half sisters are labelled "Half-brother" and "Half-sister".
- The Edit button is for the admin and signed-in members only. It opens a menu: Edit details, Add spouse (or Add another spouse), Add son or daughter. There are no other add options on the site.
- Birthplace, work, year and place of death are stored but appear only in the Edit form.

## Privacy and data rules

- Year of birth, age and year of death are never shown. The years are used only to order people.
- Do not mention the program the tree was originally made in, anywhere in the site, data or documents.
- Unknown names appear as "Name not known".
- The repository and site are public, so anyone with the link can read `data/tree.json` and these documents. The site is meant for the Itoo clan only.
- Restricting access (private repository and Cloudflare Access) is on hold by the owner's decision, not dropped. Revisit it before adding sensitive details or before many people use the site. Until then, add nothing the owner would not be comfortable having public.
- Do not copy the family data elsewhere without the owner's consent.

## Behaviour rules

- The home page is Mugi Itoo (person p109). The leaf button always goes there. On phones a list button shows everyone.
- Adding a spouse or a son or daughter from the Edit menu fills in the family links automatically.
- Spouse links are always two-way.
- The menu has an "About this site" link back to `index.html`. It is always the last item, above the grey note, and stays a blue underlined link.
- The menu ends with a small grey line "Version X.Y.Z", shown to everyone, below "About this site". The number is `const VERSION` in `tree.html`, set by hand at every release and the same on dev and live. It is not part of the five dev/live values.
- Menu order. Visitor: Member sign-in, Admin sign-in, About this site. Signed-in member: Sign out, About this site (no Admin sign-in). Admin: Review suggestions, Member codes, Download a backup file, Load a backup file, Use changes saved in this browser (only when present), Suggestions key, Sign out of admin, About this site.
- Backup download and load are for the admin only.
- "Start an empty tree" and "Restore the original family" are hidden, so members cannot wipe or reset the tree. The code is kept: `SHOW_RESET_TOOLS` set to `true` in `tree.html` shows them again.

## Year of birth rule

- The year of birth is compulsory whenever a person is added or edited, by the admin or in a member's suggestion. The form refuses to save without it, and it must be four digits and not in the future.
- If the exact year is not known, an approximate year is entered. The form says so.
- The form explains that the year is never shown on the site and is used only to keep the family in chronological order.
- The rule is checked three times: in the form, inside the save function, and when the admin approves a suggestion. A suggestion with no year cannot be approved and must be rejected.
- People who were added without a year are asked for one the next time they are edited. Linking an existing person needs no year.
- The Worker also refuses a suggestion with no year, for a new person and for an edit, so the rule holds even if someone uses an old copy of the page.

## Delete rule

- Only the admin can delete a person. Members cannot. A deleted person is gone: there is no restore option.
- The admin is asked to confirm. The message says it cannot be undone.
- If the person has children, they stay in the tree as long as they have another parent listed. The link to the deleted person is removed.
- A person cannot be deleted while any child has no other parent. The admin must delete those children first. The message names them. This is checked in the Delete button and again inside the delete function.
- Deleting someone can leave a spouse with no parents and no children. This is allowed and approved by the owner (7 December 2026). It is not blocked.

## Adding and linking people

- Add spouse and Add son or daughter (in the Edit menu) open one search box. Typing matches any part of a name and also the father's name. Each person is listed with "Son of …" or "Daughter of …" (a person with no parents listed shows "Wife of …" or "Husband of …"). No birth years or places are shown.
- Tapping a person already in the tree links them at once, without asking for a name or a year of birth. The last button, "+ Add '<typed name>' as a new person", opens the full form with the name filled in. A new person still needs a year of birth.
- Spouse list hides: the person, all their ancestors and descendants, their brothers and sisters, their current spouses, and people of the same gender. There is no warning for cousins: marriage between cousins is allowed. A new spouse can be from another family. A new spouse's own parents, brothers and sisters can never be added: they appear only through the spouse link.
- Choosing a spouse who already has a spouse, or for a person who already has one, asks for confirmation before adding an additional spouse.
- A son or daughter can be added to a father or to a mother. A new child gets this person as a parent, plus this person's spouse as the other parent if there is exactly one. With more than one spouse the site asks who the other parent is, or "Not listed". With no spouse the child has only this one parent.
- The son or daughter list also offers existing children who have only one parent, when this person is that parent's spouse. Several can be ticked (or Select all) and added together. All are checked first; if one is refused, none is added. The admin gets one commit. A member sends one suggestion per child.
- A father or mother is never added as a new person. They can only be linked from people already in the tree. The father and mother of one person must already be husband and wife: a mother can only be linked if she is already the spouse of the father. Add her as his spouse first. A person may have only a father or only a mother listed.
- The Edit form uses the same search box for Father, Mother and Spouses. Once one parent is chosen, only that person's spouses are offered for the other. The Spouses list and the Father and Mother fields are not shown when adding a new spouse.
- Age rule: a parent can't be younger than their child. The same year is allowed. The check is skipped when either year is missing. The message does not show years. It is checked when linking, in the form, and when the admin approves. Only new or changed links are checked, so older entries can still be edited.
- Members can link people too. This is sent as a "link" suggestion (no year needed). The admin approves it, and every rule is checked again against the current tree. A link that points to someone who is no longer in the tree can't be approved.
- Adoption is not part of the tree yet. A person has at most two parents (one father, one mother). Adoption will be added separately, by the owner's decision.

## Connection rule

- The root of the tree is Mugi Itoo (p109). Everyone else must descend from him, or be a spouse who married in.
- A new person can only be a son or daughter of someone already in the tree (father or mother chosen from the tree), or a spouse of someone already in the tree. There is no option to add a parent or a brother or sister.
- The form refuses to save a new person with no father, mother or spouse. The message says to open the relative's page, tap Edit, and choose Add son or daughter or Add spouse.
- An existing person cannot be edited so that they end up with no connection at all (no parents, no spouse and no children).
- The rule is checked twice: when the form is saved and again inside the save function. The Worker also refuses a new person with no parent or spouse, and an "add a parent" suggestion from an older version of the site can't be approved.
- This rule keeps strangers from being added as stray entries. It does not check whether a person really belongs to the clan; the admin's approval does that.
- "+ Add the first person" appears only when the tree is empty (which needs `SHOW_RESET_TOOLS` set to `true`). There is no "+ Add a person" button.

## Saving and admin rules

- Visitors can only read the tree. Edit, Delete and backup actions are hidden from them, and the code refuses them too.
- Only the admin can change the tree. The admin signs in from the menu by pasting a GitHub access token. The token is kept only in that browser (localStorage) and must never be written into any file, committed, or shared.
- Each save by the admin is one commit to `data/tree.json` on branch `main`, using the GitHub API. The admin reads the data through the API, so changes show at once. Visitors see them after GitHub Pages rebuilds, usually within a minute or two.
- If a save fails, the site says so and keeps retrying on the next change. The browser warns before leaving with unsaved changes.
- The token should be a fine-grained token limited to this one repository, with "Contents: Read and write" only, and it should expire (for example after 90 days).
- Photos are stored inside `data/tree.json` as small pictures (about 360 pixels). Keep them small. If the file grows past about 1 MB, move photos to separate files.

## Suggestions and approval

- Family members can suggest changes only if the admin gave them a personal member code. One code per person. The admin can remove a code at any time.
- Members can suggest a new person, an edit of details, or a link between people already in the tree. They cannot delete anyone, load backups, or add photos. Photos are never sent with a suggestion; the admin adds them.
- A suggestion never changes the tree. It waits in a private list on Cloudflare (Workers KV) until the admin approves it. Only the admin can approve or reject.
- Approving applies the change in the admin's browser and saves it to `data/tree.json` with the admin's GitHub token. The Worker never receives that token. The Worker uses a separate secret, ADMIN_KEY, for the review list and member codes.
- The review screen does not show anyone's year of birth. For edits it only says that the year of birth changed.
- The review window scrolls inside itself, so a long suggestion never hides its buttons. Reject and Approve stay at the bottom of the window while a card is on screen. A changed bio is shown as "Suggested" (new) first, then "Current", without an arrow. Short fields show "old → new".
- A suggestion is kept (not deleted) if saving to GitHub fails during approval.
- Everything uses free plans only: GitHub Pages and Cloudflare Workers and KV. Do not add anything that needs a paid plan.
- A member code works on any number of devices. There is no device limit, by choice, to keep things simple. A code that has spread is handled by removing it and creating a new one. Every suggestion still needs the admin's approval.
- The Worker's settings live in Cloudflare, not in the repository: the KV binding named `KV`, the variable `SITE_ORIGIN`, and the secret `ADMIN_KEY`. Never write `ADMIN_KEY` or any token into a file.
- The connection rule applies to suggestions too. A suggestion that points to someone no longer in the tree cannot be approved.
- If `WORKER_URL` in `tree.html` is empty, the site works without member features.
- If `worker/worker.js` changes, paste it into Cloudflare (Edit code, Deploy) before pushing the site. Pushing to GitHub does not update the Worker. The Worker must keep accepting what older versions of the site send.

## Naming standard

- The surname is spelled only "Itoo" (not Yetoo, Yatoo or Eatoo). Person IDs (for example `rayaan-rasool-yetoo-1110`) are internal, never shown, and are not renamed, because links depend on them. Muhammad variants are written "Mohd". Ghulam variants are written "Gh.". Abdul is written in full.
- "Begum" is added only to a woman who has no surname (for example Jana Begum). A woman who already has a surname keeps it (for example Inunnoor Rasool Itoo).
- Pet names and notes from the manuscripts go in the bio (for example "Known as Momi").
- Do not change existing names without the owner's approval. New entries follow this standard.

## Writing rules

- Plain, short sentences. Sentence case. Buttons say what they do.

## Versioning

- Versions look like `v1.2.0`. A new feature raises the middle number and resets the last to 0. A fix raises the last number. A major redesign raises the first number.
- Commit as often as needed. Create a release only when a feature is finished and `TESTING.md` passes.
- Release title format: `v1.2.0: Short feature name`. Release label: None.
- Update `CHANGELOG.md` with each release, and set `const VERSION` in `tree.html` to the same number.
- Until a release, changes are listed in `CHANGELOG.md` under "Unreleased".
- Releases, rollback and copying dev to live are in `DEPLOY.md`.

## Repositories and secrets

- Build and test in `itoo-kram-vessu-dev` first. `itoo-kram-vessu` receives only finished, tested code (see `DEPLOY.md`).
- Never write a token, `ADMIN_KEY` or member code in any file.
- Do not push `data/tree.json` from the computer, and pull before every push. The admin's saves go straight to GitHub.

## Process for every change

1. Read this file, `CONTEXT.md` and `TESTING.md`.
2. Make the change.
3. Run ALL the checks in `TESTING.md`, not only those for the new feature, so that nothing already working is broken. This is mandatory for every code change (feature or bug fix, however small) and is done in a simulated browser, Chromium by default (see "How the checks are run" in `TESTING.md`). Test as much as possible. The owner's hand checks in `MANUAL_TESTS.md` come in addition and never replace it. Report what was checked, and list separately what could not be checked and needs the owner to test by hand.
4. Add any new rule to this file. Update `CONTEXT.md`, keeping it to the current state and open items. Remove what is finished.
5. Update `CHANGELOG.md`.
6. The change is made and tested in the dev repository. For a release, build and check the live files as described in `DEPLOY.md`.
7. The owner commits, pushes and creates the release.

## Ideas not built (only if needed)

- Move photos out of `data/tree.json` into separate files if the file grows past about 1 MB.
- Member codes with an expiry date, a "last used" date, or a limit on sign-ins.
- Phone notification when a suggestion arrives (for example ntfy.sh).
