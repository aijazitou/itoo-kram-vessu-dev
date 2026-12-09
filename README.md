# Qom-i-ITOO Vessu

Family tree of the Itoo Kram of village Vessu, Qazigund, Anantnag, J&K, India.

## Files

- `index.html`: welcome page with a button to the tree.
- `tree.html`: the family tree (people, pages, editing).
- `style.css`: styling for the tree.
- `data/tree.json`: the family data. The site loads it, and the admin's saves update it.
- `worker/`: the Cloudflare Worker for member suggestions, and `SETUP.md` with the setup steps.
- `family-tree-backup.json`: an older copy of the family data, kept as a spare.
- `tools/`: helper scripts. `make_live.py` builds the live files from the dev files and exists in the dev repository only.
- `tools/tests/`: the saved simulated-browser tests (Chromium). Run `python tools/tests/run_all.py`. See `TESTING.md`.

## How it works

- The family data is in `data/tree.json`. The admin signs in from the menu and every save is committed to that file.
- Family members with a personal code can suggest new people and edits. Suggestions wait in a Cloudflare Worker until the admin approves them.
- Rules for the project are in `PROJECT_RULES.md`, checks to run before a release are in `TESTING.md`, and changes by version are in `CHANGELOG.md`.

## Privacy

This tree holds personal details of family members. Keep the repository private and put the site behind sign-in before sharing it.
