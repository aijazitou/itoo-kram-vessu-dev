# Project context

Current state and open items only. Rules go in `PROJECT_RULES.md`, finished work in `CHANGELOG.md`, old discussion in `CONTEXT-HISTORY.md`.

To start a new chat, upload `CONTEXT.md`, `PROJECT_RULES.md` and `tree.html`. Add only what the task needs:

- `quiz.js` for the Daily quiz.
- `style.css` for look and layout.
- `RULES_PEOPLE.md` for adding, linking, years, deleting or names. `RULES_SAVING.md` for saving, the admin or suggestions.
- `TESTING.md` and `tools/tests/pt.py` plus the one test script for the area, only when new checks must be written.
- `worker/worker.js` for Worker changes. `DEPLOY.md` for a release. `data/tree.json` only for data tasks.

Run the tests yourself (`python tools/tests/run_all.py`) and paste only the FAIL lines. One change per chat.

## Current state (26 December 2026)

- Release: `v2.16.0`. Unreleased: adoption per parent (see `CHANGELOG.md`). Its checks still need to be added to the tests.
- Before publishing: run `build_worker.py`, redeploy the Worker, run `run_all.py` with the real `data/tree.json`. Update or remove the Family quiz tests (`t_quiz.py`) and tests that expect the old Divorced button, delete rules or solid Daily quiz menu colour.
- After publishing: check on real phones, then tick adoption for adopted children already in the tree.
- Open the data file for current counts. Many people still have no year of birth.

## Splitting `tree.html` (one file per chat, move code only)

Done: `quiz.js` (not yet released).

Before publishing `quiz.js`: copy the updated `build_worker.py` into `tools/`, run it, and check that `worker/worker.js` does not change.

Next, in this order:

1. `related.js` (How are we related?; the quiz builder must read it too).
2. `links.js` (linking people already in the tree).
3. `admin.js` (menu, backup, review, history, member codes).
4. `editor.js` (the edit window).
5. `data.js` (loading and saving). Keep the five dev/live values where `make_live.py` and `pt.py` read them, or update both.

For each file: add it to `make_live.py`, `t_concurrency.py`, `DEPLOY.md`, `TESTING.md` and `PROJECT_RULES.md`, give its script tag `?v=VERSION`, and run all tests.

## Other optimising (after the split)

- Move photos out of `data/tree.json` into a `photos/` folder. Test saving when the file is over 1 MB.
- Run the tests on each push with GitHub Actions.
- Move the quiz and menu rules out of `PROJECT_RULES.md`.
- Consider Claude Code instead of uploading files to chats.

## To do

- Kashmiri words still missing: co-wife, great-grandchildren and further down. English is shown until the owner gives them.
- Rejection reason shown to the member: wanted, not built.
- Messages between admin and member: wanted, not decided. Advice was to do the rejection reason first.
- Close the GitHub issues for the connecting line bug and `tools/make_live.py`, if still open.

## Future ideas (to bring more people to the site)

Agreed, to be built one per chat, in this order: "Invite a relative" (WhatsApp message with a link to that person), "My line to Mugi Itoo" (chain of fathers and the generation, as a card to share). The Family quiz was removed (December 2026). Quiz ideas not built: questions on recently added people and on the steps up to Mugi Itoo (after "My line" exists), a longer round.

Quiz ideas to be done (22 December 2026):

- Challenge a relative (first choice): a WhatsApp link that gives the same 5 questions. If the tree is edited first, a question may differ or be skipped.
- Score squares in the shared message (🟩🟩🟥🟩🟩), in the same change as Challenge a relative.
- Today's quiz: the same 5 questions for everyone each day.
- My family quiz: questions about the player's own relatives, using "Find myself".
- Tap a name in the answers to open that person in the tree.
- Photo questions ("Who is this?"), once enough people have photos.
- Report a mistake (preferred from this group): a button on each answer; may reuse suggestions (check the Worker first).
- Choose a topic: Kashmiri words, relatives or numbers.
- Levels: Easy (close relatives, familiar words) and Hard (grandfathers' brothers, in-law terms).
- Badges, such as "Kashmiri words expert" or a 7-day streak, kept in the browser.
- Did you know?: one family fact after the score.
- Leaderboard: held off (needs Worker changes and stored names; scores easy to fake).

Other ideas, in order of how likely each is to bring people.

- Urdu language option, on hold (English and Urdu only, for names, buttons and messages).
- Missing details list, so people can see where to help.
- Family stories: history of the Kram and the village.
- "Add to home screen" on phones.

## Open questions

- Guest suggestions: anyone with the link can send one, with an unchecked name. Watch the Review list for junk. If it is a problem, options are a shared family passphrase, or a limit of one device per day. Not built.
- Privacy: when to restrict access. The repository, the site and these documents are public. Encrypting the family data is one option (not decided). Decide before inviting many people.
- Adoption: built. Rules are in `RULES_PEOPLE.md`. Members and guests can’t suggest adoption links.
- Safeguard: refuse to save an empty or much smaller tree. Built for merged saves only (stops when less than half of the people remain); a plain save from a page that is up to date is not checked.

## Data still to do

- Manuscript pages 1 to 3 are to be added (pages 4 and 5 are done).
- Held back until confirmed: Suli (Sultan Ahmad) and his five children (Mohd, Zeba, Saja, Mala, Taja). He may be a ghar damaad married to Sara Begum, daughter of Ramzan (son of Mohd).
- Names (Mohd, Gh., Begum and so on) are not standardised yet. Each rename needs the owner's approval. Suggestions are in the page 5 draft sheet "Names to standardise".
- `ab-ahad-itoo-fst7` (son of `p124`) and `p10` are two different people, both "Ab Ahad Itoo". Do not merge them.
