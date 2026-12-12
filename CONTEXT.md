# Project context

Current state and open items only. Rules go in `PROJECT_RULES.md`, finished work in `CHANGELOG.md`, old discussion in `CONTEXT-HISTORY.md`.

To start a new chat, upload `CONTEXT.md`, `PROJECT_RULES.md` and `tree.html`. Add only what the task needs:

- `style.css` for look and layout.
- `RULES_PEOPLE.md` for adding, linking, years, deleting or names. `RULES_SAVING.md` for saving, the admin or suggestions.
- `TESTING.md` and `tools/tests/pt.py` plus the one test script for the area, only when new checks must be written.
- `worker/worker.js` for Worker changes. `DEPLOY.md` for a release. `data/tree.json` only for data tasks.

Run the tests yourself (`python tools/tests/run_all.py`) and paste only the FAIL lines. One change per chat.

## Current state (12 December 2026)

- Released: `v2.7.0: Approved history and member codes`.
- In dev, not released (to be v2.8.0): "What’s new" screen.
- Open the data file for current counts. Many people still have no year of birth.

## To do

- Rejection reason shown to the member: wanted, not built.
- Messages between admin and member: wanted, not decided. Advice was to do the rejection reason first.
- `t_history.py` is named in `TESTING.md` but is not in the dev repository. Add it and list it in `run_all.py`.
- Close the GitHub issues for the connecting line bug and `tools/make_live.py`, if still open.

## Open questions

- Privacy: when to restrict access. The repository, the site and these documents are public.
- Adoption (version not set): rules not agreed, nothing to be built until they are. Questions are in the GitHub issue (number to add). Idea so far: a second list of adoptive parents, shown in its own frame. A Worker update is needed if members can suggest these links.
- "Member codes" window: a long list may be clipped, as the review window was before v2.5.1. Fix or leave?
- Safeguard: refuse to save an empty or much smaller tree. Not built.

## Data still to do

- Manuscript pages 1 to 3 are to be added (pages 4 and 5 are done).
- Held back until confirmed: Suli (Sultan Ahmad) and his five children (Mohd, Zeba, Saja, Mala, Taja). He may be a ghar damaad married to Sara Begum, daughter of Ramzan (son of Mohd).
- Names (Mohd, Gh., Begum and so on) are not standardised yet. Each rename needs the owner's approval. Suggestions are in the page 5 draft sheet "Names to standardise".
- `ab-ahad-itoo-fst7` (son of `p124`) and `p10` are two different people, both "Ab Ahad Itoo". Do not merge them.
