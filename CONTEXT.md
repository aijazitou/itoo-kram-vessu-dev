# Project context

The project's memory. Read this and `PROJECT_RULES.md` first. Update this file after every discussion, and put agreed rules in `PROJECT_RULES.md`. The full dated log of earlier chats is in `CONTEXT-HISTORY.md` (only needed for old details).

To start a new chat, upload: `CONTEXT.md`, `PROJECT_RULES.md`, `TESTING.md`, `tree.html`, `style.css`, `worker/worker.js`. Add `data/tree.json` only if the task needs the real data.

## Current state (9 December 2026)

- Released: `v2.5.1: Review screen scrolls` (9 December 2026). Before it: `v2.5.0: Version number in the menu` (9 December 2026) and `v2.4.1: Menu tidy-up and tree line fix` (8 December 2026).
- Files: `index.html`, `tree.html` (no data inside), `style.css`, `data/tree.json` (the family data, 255 people when last seen), `worker/worker.js` and `worker/SETUP.md` (Cloudflare Worker for member suggestions), `tools/rename_surname.py` (one-off, already used), `tools/make_live.py` (builds the live files from the dev files; dev repository only), `tools/scripts/` (simulated-browser test scripts: `run_all.py`, `pt.py`, `t_reg.py`, `t_review.py`, and `README.md`), documents.
- Root: Mugi Itoo (p109). Everyone else descends from him or married in.
- The family data was damaged once: `data/tree.json` on GitHub contained only the text "Incoming branch content, verbatim." (a merge conflict). It was restored from GitHub history or from the 255-person copy. Do not push `data/tree.json` from the computer, and pull before every push.
- Data facts: 176 of the 255 people have no year of birth (each is asked for one when edited). 123 people have only a father listed.
- Tests: saved in `tools/scripts/` (`run_all.py`, `pt.py`, `t_reg.py`, `t_review.py`). They run in a simulated Chromium browser (Playwright, GitHub and Worker mocked). Hand checks on a real phone and laptop are still the owner's job (`MANUAL_TESTS.md` and `TESTING.md`).

## Dev and live copies (set up 8 December 2026)

Work is built and tested on the dev copy first. When it works, the changes are copied to the live copy. No keys, tokens or codes are written here.

| | Dev | Live |
|---|---|---|
| Repository | `itoo-kram-vessu-dev` | `itoo-kram-vessu` |
| Site | `https://aijazitou.github.io/itoo-kram-vessu-dev/` | `https://aijazitou.github.io/itoo-kram-vessu/` |
| Cloudflare Worker | `itoo-suggestions-dev` (`https://itoo-suggestions-dev.nvr4getmi.workers.dev/`) | `itoo-suggestions` (`https://itoo-suggestions.nvr4getmi.workers.dev/`) |
| Cloudflare KV namespace (binding `KV`) | `itoo-suggestions-dev` | `itoo-suggestions` |
| GitHub token | its own, limited to the dev repository | its own, limited to the live repository |
| Admin key (`ADMIN_KEY`) | different from live | different from dev |

- Five lines in `tree.html` differ between dev and live. Dev: `REPO.repo='itoo-kram-vessu-dev'`, `WORKER_URL` ending `itoo-suggestions-dev.nvr4getmi.workers.dev/`, `TOKEN_KEY='itoo-dev-admin-token'`, `KEY_KEY='itoo-dev-admin-key'`, `MEMBER_KEY='itoo-dev-member'`. Live: `itoo-kram-vessu`, `itoo-suggestions.nvr4getmi.workers.dev/`, `itoo-admin-token`, `itoo-admin-key`, `itoo-member`. `OLD_KEY` is the same in both.
- The dev site is blue and the live site uses the autumn colours. `tools/make_live.py` removes the dev colour from `tree.html` and `index.html` and sets the live theme colour.
- Why the storage names differ: the Worker and the browser only see the site address without the path, so both sites share one address and one browser storage. Different names keep the sign-ins apart.
- `SITE_ORIGIN` in both Workers is `https://aijazitou.github.io` (no path), the same for both.
- Copy from dev to live only `tree.html`, `style.css`, `index.html` and `worker/worker.js`. Never copy `data/tree.json` between the repositories. Live data can be copied into dev when a task needs it, never the other way.
- The five live values are never edited by hand: the script sets them and checks them. The checks are in `TESTING.md`, "Dev and live copies".
- Method for the copy: the script `tools/make_live.py` (decided 8 December 2026, in the dev repository only). Steps:
  1. In the dev repository folder run `python tools/make_live.py` (dry run: shows the 5 value changes, the colour changes and the result of its checks, writes nothing).
  2. Run `python tools/make_live.py --write`. The four live files appear in `live-build/` (add `live-build/` to `.gitignore` in the dev repository).
  3. Copy those four files into the live repository folder. Do not copy anything else, and never `data/tree.json`.
  4. Run `python tools/make_live.py --check <live repository folder>`. It must say OK.
  5. If `worker/worker.js` changed, paste it into the live Worker in Cloudflare and deploy it first. Then pull, commit and push the live repository.
- The script stops without writing anything if a dev value is missing or edited, if dev text or something that looks like a token is left in a live file, or if the output folder holds other files. It keeps the files' line endings. It was tested on a simulated dev folder (10 cases).

## Decisions made

**Page and menu**
- Person page shows only: search bar, photo and name (grey dot if passed away), family tree (scrolls sideways), About with the bio (full width, wraps), and an Edit button below the bio. No facts block, no lists, no legends, no Living or Passed away text.
- Edit button is for the admin and signed-in members only. It opens a menu: Edit details, Add spouse (or Add another spouse), Add son or daughter. Nothing else adds people. No "+ Add a person" button (only "+ Add the first person" on an empty tree).
- Birth year and death year are stored but never shown. Birthplace, work and death place appear only in the Edit form.

**Adding and linking people**
- A new person can only be a son or daughter of someone in the tree, or a spouse (who may be from another family). A new spouse's own parents, brothers and sisters can never be added.
- No option to add a parent or a brother or sister. A father or mother is only linked from people already in the tree, and the mother must already be the father's spouse. A person may have only a father or only a mother.
- A son or daughter can be added to a father or to a mother. The son or daughter list also offers existing children who have only one parent, when the person is that parent's spouse.
- A search box with a tappable list is used everywhere (matches any part of the name and the father's name; shows "Son of …" or "Daughter of …"). Picking an existing person links them at once, with no name or year asked.
- Spouse list hides the person, ancestors, descendants, brothers and sisters, current spouses and people of the same gender. Cousins may marry (no warning). Adding a second spouse asks for confirmation.
- Age rule: a parent can't be strictly younger than the child (same year allowed, missing years skipped, no years shown in the message). Only new or changed links are checked.
- Adoption is not built. A person has at most two parents. The owner will ask for it separately (idea discussed: a second list of adoptive parents, shown in its own frame).

**Menu (8 December 2026)**
- The member button reads "Sign out" (was "Sign out of member"). "Sign out of admin" stays. Released in v2.4.1.
- Backup download and load are admin only. The owner knows `data/tree.json` is still public on GitHub.
- Order and rules are in `PROJECT_RULES.md`, "Behaviour rules". Released in v2.4.1.

**Welcome page (8 December 2026)**
- On `index.html`, the order is: "View the family tree" button, then the "Help us complete the tree" box, then "The family tree is created and maintained by Aijaz Itoo." at the bottom.
- The "Help us complete the tree" text and box stay unchanged. Vertical spacing and leaf/button sizing are tightened so "View the family tree" is visible on big phones without scrolling first (it is fine if "Help us complete the tree" sits below the fold on smaller screens).

**Year of birth, delete, members, release**
- Year of birth is required when adding or editing (admin and members), checked in the form, in the save function, on approval, and in the Worker. Approximate years are fine. Linking an existing person needs no year.
- Only the admin can delete. Deleted is deleted, with one confirmation. A person can't be deleted while a child has no other parent (delete those children first).
- Members can suggest new people, edits and links. The admin approves. Every rule is checked again on approval. Old "add a parent" suggestions can only be rejected.
- Every change needs the full `TESTING.md` run, and the Worker must be updated in Cloudflare before the site is pushed when the Worker changes. A release holds code only; roll back by copying back only `tree.html`, `style.css`, `index.html` and `worker/worker.js`, never the whole repository.
- Surname is "Itoo" everywhere (names and bios). Person IDs such as `rayaan-rasool-yetoo-1110` are internal and stay.
- There is no rule about the surname of adopted sons or ghar damaad. The old rule was removed on 7 December 2026 and is not enforced.
- A spouse with no parents and no children is allowed (approved by the owner, 7 December 2026). Deleting a person is not blocked for this reason.
- The owner updates the data by hand, one person at a time. Counts in the documents (people, no birth year, only a father) may be out of date and are not a problem.
- Ahad Bhat cleanup done (7 December 2026): `p10` is now "Ab Ahad Itoo", with Khadim Ded (`p94`) as his only parent. `p95` and the empty duplicate `ahad-bhat-otje` were deleted. The other "Ab Ahad Itoo" (`ab-ahad-itoo-fst7`, son of `p124`) is a different person.

## Next up

Full descriptions are in GitHub Issues. Copy the issue number here when it exists (GitHub gives it automatically).

**After v2.4.1**
- Close the GitHub issues for the connecting line bug and `tools/make_live.py`, if they are open.
- Check that `live-build/` and `tools/scripts/output/` are in `.gitignore` in the dev repository.

**Later release (feature, was v2.5.0, now moved)**
- **Feature: Adoption, adoptive parents** (label enhancement). Rules are NOT agreed yet. All the open questions are in the issue. Do not build anything until the owner has answered them, and then put the agreed rules in `PROJECT_RULES.md`. Needs a Worker update in Cloudflare if members can suggest adoptive links. Issue number: to add.

**Review screen fix (9 December 2026, v2.5.1)**
- Bug: the "Suggestions waiting" window did not scroll, so a long suggestion hid Reject and Approve (phone and laptop). The window was missing the flex layout the other windows have. Fixed in `style.css` (`#reviewDlg`), with sticky Reject and Approve per card (owner chose option C) and a bio shown as "Suggested" then "Current" without an arrow (owner's choice). Short fields are unchanged.
- The "Member codes" window (`codesDlg`) is built the same way and may clip a long list of codes the same way. Not changed: owner to decide.
- The test suggestion from "Test" (9 December 2026) was left alone.

**Version number (9 December 2026)**
- The menu ends with a small grey line "Version 2.5.0", shown to everyone and the same on dev and live. It comes from `const VERSION` in `tree.html`, changed by hand at every release (checked in `TESTING.md`, "Before a release").
- New `MANUAL_TESTS.md` holds the owner's hand checks (quick check, layout, admin and saving, members and the Worker, before copying to live). `TESTING.md` refers to it.
- The home button idea was dropped: the leaf button on the right of the header already goes to Mugi Itoo.
- v2.5.0 now carries this change, so Adoption moves to a later version (owner to confirm the number, suggested v2.6.0).

## Open questions

- Safeguard idea: make the site refuse to save an empty or much smaller tree, so an empty save can never overwrite the data. Not built.
- Manuscript pages 1 to 3 are still to be added. Suli (Sultan Ahmad) and his five children are held back until confirmed.
- Other names (Mohd, Gh., Begum and so on) are not standardised yet (page 5 draft sheet "Names to standardise"). Needs the owner's approval per rename.
- `README.md` says to keep the repository private; `PROJECT_RULES.md` says privacy is on hold and the repository is public. The owner should decide which is right. Privacy (private repository and Cloudflare Access) is on hold.
- Adoption: rules still to be agreed. See "Next up" and the GitHub issue.