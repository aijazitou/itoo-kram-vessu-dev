# Daily quiz (live, from v2.15.0)

## Set up on live (first time)

Do the steps in this order.

1. In Cloudflare, open Storage & databases, D1, and create `itoo-quiz`. The Worker makes its own tables. Do not use `itoo-quiz-dev`.
2. In the live Worker `itoo-suggestions`, open Settings, Bindings. Add a D1 database: `itoo-quiz`, variable name `DB`.
3. In the same Worker, add the variable `TREE_URL` = `https://aijazitou.github.io/itoo-kram-vessu/data/tree.json`. Open that address in a browser first; it must show the family data.
4. On the live site, sign in as admin and use "Download a backup file". Keep it on the computer, not in a repository.
5. In PowerShell, build the live files:

       cd D:\Personal\Kashmiri\itoo-kram-vessu-dev
       python tools/make_live.py
       python tools/make_live.py --write

6. Pull the live repository. Then copy everything inside `live-build/` into it, keeping the `worker` folder.
7. Check the live folder. It must say OK:

       python tools/make_live.py --check D:\Personal\Kashmiri\itoo-kram-vessu

8. In the live Worker, choose Edit code. Paste all of `worker/worker.js` from the **live** folder (not the dev one), then Deploy.
9. Commit and push the live repository. Do not copy or commit `data/tree.json`.
10. Do the checks below. Then create the GitHub release `v2.15.0: Daily quiz`.

## Later changes

- `tools/build_worker.py` is run in the dev folder only. It is not needed in the live repository.
- After changing quiz or relation code, run it in dev, redeploy the dev Worker and test. Then copy to live as above (steps 5 to 9).
- The D1 database, binding and `TREE_URL` are set up once. Do not create them again.

## Check on phones (live site)

Claims and scores here are real. Play under your own name.

- [ ] Claim a name; a second phone is refused; Release a name (admin) works. Release any name you claimed only for testing.
- [ ] Before Start, the right family is named; counting questions say "in …’s family".
- [ ] Play: time and rank look right; a second try is not offered.
- [ ] The top three have a cup or medal (not for 0 out of 5) and your row says "You".
- [ ] Cloudflare metrics for the live Worker show no "exceeded CPU" errors.
- [ ] After 8:00 AM IST there is a new quiz and yesterday's winner shows.
- [ ] Buttons are side by side on a small phone, light and readable.

## How it works

- Living people in the tree play; one name per phone; the admin can release a name. A member can move their name to a new phone.
- Questions cover only the player's section: go up 3 steps (father; mother if only her parents are recorded; husband or wife if the player has no parents recorded), then take all descendants and their husbands and wives. Under 30 people, go higher. The start screen names the section. The Family quiz covers the whole tree.
- 5 random questions, 1 minute, one try a day, new at 8:00 AM IST. Most right wins, then shortest time.
- The Worker picks, times and marks. Names, scores and times are visible to anyone with the link.
