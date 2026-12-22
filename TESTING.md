# Testing

Run all the tests after every change, before a release: `python tools/tests/run_all.py`. Add `--verbose` to list every check that passed.

Hand checks on real devices and real services are in `MANUAL_TESTS.md`. Use them for periodic checks and before each release.

## How the tests are run

- **Mandatory.** Every time the code changes (a new feature or a bug fix, however small), all the tests are run, not only those for the changed area. Add new checks for every new feature or fix.
- The tests drive Chromium (Playwright for Python): a real browser with real layout, scrolling, tapping and dialogs. It runs invisibly. Use another simulated browser only if Chromium cannot start, and say so in the report.
- Two sizes: phone 390 x 800 (with touch) and laptop 1280 x 800.
- GitHub and the Worker are replaced by test copies, so no real commit is made and no real suggestion is sent. The site is served from the repository folder.
- One-time setup: `pip install playwright`, then `playwright install chromium`.
- For a bug fix, also run the new test against the old files. It must fail there and pass on the fix.
- A check must be able to fail. Never write a check that is always true.
- `t_children.py` and `t_links.py` use their own small made-up family (in `pt.py`), so their result does not depend on `data/tree.json`. Only `t_data.py` and `t_reg.py` read the real data.
- When reporting, list what was checked and, separately, what could not be checked.
- Screenshots go to `tools/tests/output/`, which `.gitignore` leaves out. Fonts cannot load in the sandbox, so the "failed to load resource" font error is ignored.

## What each script covers

- `t_data.py` (no browser): `data/tree.json` is valid and follows the rules: unique ids, sensible years, links point to real people, spouse links both ways, at most two parents who are husband and wife (or divorced), no one their own ancestor, no parent younger than a child, everyone descends from Mugi Itoo (p109) or married in (former spouses count), surname spelled "Itoo", no token or ADMIN_KEY in any file. It first proves each rule on a tiny tree. Old exceptions the owner accepts go in `ACCEPTED` at the top. It also reports how many people have no year of birth and warns if the file is over 1 MB (information only). Run it after every batch of manuscript entries.
- `t_reg.py`: welcome page and opening; phone and laptop layout; no search bar on the phone person page, the search icon opens the list with the search box ready; little space under the name; person page order and what is not shown; privacy (no years, no old spellings); visitor, member and admin menus; two wives; add, edit and delete a person; year and name refusals; spouse link; member suggestion; approval refusals; site with `WORKER_URL` empty.
- `t_children.py`: Add son or daughter. The list for a mother, father and a woman with no husband; ticking, Select all, search; one refused child means none added; admin one commit; member one suggestion per child, and a send that fails part way; new child through the form for every parent case; age refusal; the full name in About.
- `t_links.py`: spouse list rules; confirmation for a second marriage; new spouse through the form; Edit form father and mother lists and age rules; removing all links; direct checks of each rule; a member's spouse link; approvals (parent link, spouse link, new person) and cards that can't be approved; failed save to GitHub then retry; delete rule; backup download and load.
- `t_review.py`: the "Suggestions waiting" window: scrolling, buttons that stay visible, Suggested before Current, approve and reject.
- `t_history.py`: the Worker's history and code reset (real `worker.js`, test storage); the member and admin history screens.
- `t_news.py`: What’s new: the dot, notes for visitor, member and admin, only the last three releases shown, and notes held until `VERSION` reaches them. It uses a made-up list of notes put into the page by the test, so adding or removing real notes never breaks it. One check opens the real notes and only looks that they list a release that has been reached.
- `t_share.py`: the Share on WhatsApp button: shown to everyone, its message and link, and opening a shared link.
- `t_preview.py` (no browser): the link preview tags, the picture, and that `make_live.py` changes the address and copies the picture.
- `t_related.py`: How are we related: relation names, marriage cases, search, shared result link.
- `t_kinship.py`: the Kashmiri names in How are we related?: every word in a made-up family (direct line, brothers and sisters, uncles and aunts and their husbands and wives, the eight cousin words, nephews and nieces, grandfather's brother and sister, all the in-law words, Soni), the English-only cases, the step words, the chain for Sajuv and Soni, phone and laptop.
- `t_quiz.py`: the Family quiz. Part 1 builds 150 rounds (1,500 questions) from the real `data/tree.json` and checks each question against the raw data with its own logic, not the page's: five questions per round, four different answers, one right, the right person or number or Kashmiri word for every kind of question, no wrong answer that is also right, no similar or repeated names, no years or ages, every kind of question made at least once, parents shown for everyone asked about, the lists matching the numbers, right answers spread over A to D, no person twice in a round, one of each kind, a round built in under a second. It also checks that a renamed person shows with the new name, that two people with the same name are both left out, that 50 rounds in a row (250 questions) have no repeat, and that the browser remembers at most 300 and forgets the oldest first. Part 2 plays it on a phone and a laptop: menu place, start screen, right and wrong answers (colours, tick and cross, the letter given), locked buttons, Next focused, keys A to D and 1 to 4, a tap outside does not close it, the score, all five answers, the WhatsApp link (score only), the streak and best score, Play again (none of the first round's questions), closing and opening again, no sideways scroll, tap size; streak cases (yesterday, two days missed, already today, first time); a damaged saved record; visitor, member and admin all see it; a very small tree gives a short round or a plain message. It also checks the three buttons under the bio on every person page (Family quiz, Share on WhatsApp, Edit: order, size, below the bio, same for members and admin, Edit hidden when suggestions are off) and that the Family quiz button opens the quiz. Needs the real data. The Kashmiri words in it are typed again in the test (`MEAN`), so a typo in the page is caught.
- `t_app.py`: Save as an app, the icon files, scrolling windows, years for the admin only, removed fields.
- `t_guest.py`: guests (not signed in): the real `worker.js` with test storage (a name is required, bad suggestions and wrong codes are refused, the pending list shows the guest flag, approval leaves no history, member suggestions still work, the 30 a day limit); on the site, the Edit button for visitors, the name box (empty refused, Cancel, asked only the first time, then used at once, Change my name), edit, spouse link and several children as a guest, no member menu items, the Review screen marking guests, and no guest editing when `WORKER_URL` is empty.
- `t_tree.py`: the grey Parents / Parent / Husband / Wife line in the list (priority, two wives, none, no years for visitors, years below for the admin); no years in the tree tiles (admin too), the smaller photo on phones; the family tree box scrolls to the person opened (middle of the box, or fully in view at either end), among many brothers and sisters, by tapping and by link.
- `t_concurrency.py`: two admin sessions (phone and laptop) saving to the same file, with a fake GitHub that refuses an old version number. A stale page keeps the other device's people and its own; the stale page shows them afterwards; one person changed on both devices and a link to a deleted person are refused and nothing is overwritten; a save that wipes most of the tree is stopped; an idle page refreshes and a page with unsaved changes does not. It stands alone (`python t_concurrency.py <folder with tree.html>`). Move it into `tools/tests/` and add it to `run_all.py`.
- `t_me.py`: Who are you?: the question on a first visit (Not now, the cross, own-name search), choosing, the start page and leaf button, Find myself and Go to Mugi Itoo, forgetting, a shared link (asked next time), a saved person who was deleted, laptop, members (saved choice wins, browser's choice sent when nothing is saved, choosing and forgetting reach the Worker, sign-in takes the saved choice), `WORKER_URL` empty; and the spouse search matching the person's own name only. It checks the Worker's side only through the test copy; the real `worker.js` was run by hand under Node (set, get, clear, bad id, wrong code, reset keeps it).
- `t_new.py`: New in the tree: the list (30 days, newest first, at most 50, no date and 31 days left out, "Added today / yesterday / N days ago", "Son of …", no years, tapping a row); the New tag in the list on phone and laptop; the dot (shown, cleared by opening, stays cleared after a reload, back when someone newer is added, none when nobody is new); empty list; a bad date ignored; the admin: a new person and a new spouse get today's date, an edit keeps the date, an old person edited gets none, linking a person already in the tree gives none, no dot for the admin's own additions; approving a suggested person gives the date.
- `pt.py`: shared toolkit. `setup()` and `newpage()` take `me=`: by default the test browser has already answered "Who are you?" with Not now, so the question does not open over the other tests; `me=None` leaves it unanswered. `run_all.py`: runs all the scripts.

## Not covered by the scripts

Check these by hand, or ask for a test:

- No mention of the program the tree was made in, anywhere (search the site and data for its name).
- Photo: add, appears everywhere the person appears, remove, placeholder returns.
- Member codes screen: create, copy and remove a code; a removed code stops working (needs the real Worker, see `MANUAL_TESTS.md` D).
- A wrong admin token is refused, a correct one signs in, Sign out hides the edit buttons, a visitor sees a change after about two minutes (real GitHub, `MANUAL_TESTS.md` C).
- Half brothers and half sisters are labelled.
- With `SHOW_RESET_TOOLS` set to `true`: the reset buttons appear, and "+ Add the first person" works without a connection. Set it back to `false` afterwards.

## Dev and live copies (before copying dev to live)

The steps are in `DEPLOY.md`. `python tools/make_live.py --check <folder>` does the value and secret checks.

- [ ] `python tools/make_live.py` (dry run) lists the 5 value changes and the colour change in `tree.html` and `index.html`, says "All checks passed on the live files" and writes nothing.
- [ ] After `--write`, `live-build/` holds exactly `tree.html`, `style.css`, `index.html`, `install.js`, `manifest.webmanifest`, `worker/worker.js` and the four pictures in `icons/`. `data/tree.json` is not copied.
- [ ] `--check <live repository folder>` says OK. The same `--check` on the dev folder fails and lists the dev values (proof that the check works).
- [ ] In the live files, `REPO.repo` is `itoo-kram-vessu`, `WORKER_URL` is `https://itoo-suggestions.nvr4getmi.workers.dev/`, and `TOKEN_KEY`, `KEY_KEY` and `MEMBER_KEY` are `itoo-admin-token`, `itoo-admin-key` and `itoo-member` (no "dev"). The live files have no `dev-colour` block and no `#1F66B0`.
- [ ] No token, ADMIN_KEY or member code is in any file.
- [ ] If `worker/worker.js` changed, it has been pasted into the live Worker and deployed before the live site is pushed.
- [ ] On dev: a save makes one commit in `itoo-kram-vessu-dev` and none in `itoo-kram-vessu`. A dev member code is refused on live, and the other way round. Signing in as admin on dev does not sign you out of live.

## Before a release

- [ ] `run_all.py` passes, and `MANUAL_TESTS.md` passes.
- [ ] `PROJECT_RULES.md` (and the rules files) are up to date, and `CHANGELOG.md` has an entry.
- [ ] `const VERSION` in `tree.html`, the release and the newest `CHANGELOG.md` entry match.
- [ ] The "Dev and live copies" checks pass.
