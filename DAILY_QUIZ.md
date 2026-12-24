# Daily quiz (unreleased)

## Set up on dev
1. Cloudflare, Storage & databases, D1: create `itoo-quiz-dev`. The Worker makes its own tables.
2. Dev Worker, Settings, Bindings: add D1 database, variable name `DB`.
3. Variables: add `TREE_URL`, the full web address of the dev site's `data/tree.json`.
4. Edit code: paste all of `worker/worker.js`, Deploy. Then push `tree.html`, `style.css` and `tools/build_worker.py`, and copy the changed tests to `tools/tests`.

## Rules (add to PROJECT_RULES.md)
- Living people in the tree play; one name per phone; the admin can release a name. A member can move their name to a new phone.
- Questions cover only the player's section: go up 3 steps (father; mother if only her parents are recorded; husband or wife if the player has no parents recorded), then take all descendants and their husbands and wives. Under 30 people, go higher. Answers and counts come from this section; no "top of the tree" question. The start screen names the section. Family quiz is unchanged.
- 5 random questions, 1 minute, one try a day, new at 8:00 AM IST. Most right wins, then shortest time.
- The Worker picks, times and marks. Names, scores and times are visible to anyone with the link.
- After changing quiz or relation code in `tree.html`, run `python tools/build_worker.py` and redeploy the Worker.

## Check on phones
- [ ] Claim a name; a second phone is refused; Release a name (admin) works.
- [ ] Play: time and rank look right; a second try is not offered; closing half way counts.
- [ ] Start works 10 times with different names; Cloudflare metrics show no "exceeded CPU" errors.
- [ ] After 8:00 AM IST there is a new quiz and yesterday's winner shows.
- [ ] Before Start, the right family is named; counting questions say "in …’s family".
- [ ] Buttons are side by side on a small phone, light and readable.
