# Project context

Current state and open items only. Rules go in `PROJECT_RULES.md`, finished work in `CHANGELOG.md`, old discussion in `CONTEXT-HISTORY.md`.

To start a new chat, upload `CONTEXT.md`, `PROJECT_RULES.md` and `tree.html`. Add only what the task needs:

- `style.css` for look and layout.
- `RULES_PEOPLE.md` for adding, linking, years, deleting or names. `RULES_SAVING.md` for saving, the admin or suggestions.
- `TESTING.md` and `tools/tests/pt.py` plus the one test script for the area, only when new checks must be written.
- `worker/worker.js` for Worker changes. `DEPLOY.md` for a release. `data/tree.json` only for data tasks.

Run the tests yourself (`python tools/tests/run_all.py`) and paste only the FAIL lines. One change per chat.

## Current state (14 December 2026)

- Unreleased: "Recently added people" (was "New in the tree"; `added` date on new people, menu list, dot, "New" tag; Worker unchanged; people already in the tree have no date). Also "Who are you?" (first-time question, start page, Find myself, a member's choice kept in the Worker; Worker changed: dev Worker first, then live). Spouse search now matches only the person's own name. Also: saving from two devices no longer overwrites the other device's changes (3-way merge by person, `t_concurrency.py`); needs `run_all.py` with the existing fake GitHub, and the two-device hand check in `MANUAL_TESTS.md` C. Also: new home screen icon (blue dev, orange live); fix for the oversized photo on phones; search icon replaces the search bar on the phone person page; less space under the name; tree scrolls to the opened person. Guests can now suggest changes (Worker changed: paste it into the dev Worker, test, then the live Worker before the site). Also: a shorter menu (one "Sign in", Manage and Backup groups, "What’s new" for the admin only, no "Go to Mugi Itoo", Sign out just before About this site); the surname spelling rule is removed. Worker unchanged. Also: Kashmiri names in "How are we related?" (Worker unchanged; words in `RULES_PEOPLE.md`). Also: "Family quiz" (menu, 10 questions, streak and last 300 questions kept in the browser; Worker unchanged; `t_quiz.py`; needs the hand checks in `MANUAL_TESTS.md` A5, and the menu lists in the other test scripts updated). Still to do: run `run_all.py` with the real data, check on real phones and the real Worker.

- Released: `v2.8.0`. Built, not yet released: `v2.9.0: Save as an app`.
- Tests pass on made-up data. Still to do: run them with the real `data/tree.json`, and check on real phones.
- Open the data file for current counts. Many people still have no year of birth.

## To do

- Kashmiri words still missing: co-wife, great-grandchildren and further down. English is shown until the owner gives them.
- Rejection reason shown to the member: wanted, not built.
- Messages between admin and member: wanted, not decided. Advice was to do the rejection reason first.
- Close the GitHub issues for the connecting line bug and `tools/make_live.py`, if still open.

## Future ideas (to bring more people to the site)

Agreed, to be built one per chat, in this order: "Invite a relative" (WhatsApp message with a link to that person), "My line to Mugi Itoo" (chain of fathers and the generation, as a card to share). The family quiz with a streak is built (unreleased). Quiz ideas not built: questions on recently added people and on the steps up to Mugi Itoo (after "My line" exists), a longer round.

Other ideas, in order of how likely each is to bring people.

- Urdu language option, on hold (English and Urdu only, for names, buttons and messages).
- Missing details list, so people can see where to help.
- Family stories: history of the Kram and the village.
- "Add to home screen" on phones.

## Open questions

- Guest suggestions: anyone with the link can send one, with an unchecked name. Watch the Review list for junk. If it is a problem, options are a shared family passphrase, or a limit of one device per day. Not built.
- Privacy: when to restrict access. The repository, the site and these documents are public. Encrypting the family data is one option (not decided). Decide before inviting many people.
- Adoption (version not set): rules not agreed, nothing to be built until they are. Questions are in the GitHub issue (number to add). Idea so far: a second list of adoptive parents, shown in its own frame. A Worker update is needed if members can suggest these links.
- Safeguard: refuse to save an empty or much smaller tree. Built for merged saves only (stops when less than half of the people remain); a plain save from a page that is up to date is not checked.

## Data still to do

- Manuscript pages 1 to 3 are to be added (pages 4 and 5 are done).
- Held back until confirmed: Suli (Sultan Ahmad) and his five children (Mohd, Zeba, Saja, Mala, Taja). He may be a ghar damaad married to Sara Begum, daughter of Ramzan (son of Mohd).
- Names (Mohd, Gh., Begum and so on) are not standardised yet. Each rename needs the owner's approval. Suggestions are in the page 5 draft sheet "Names to standardise".
- `ab-ahad-itoo-fst7` (son of `p124`) and `p10` are two different people, both "Ab Ahad Itoo". Do not merge them.
