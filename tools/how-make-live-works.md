# How make_live.py works

Personal reference for the Qom-i-ITOO Vessu project.

`make_live.py` builds the live copy of the site from the dev copy. It copies the dev code, changes the few values that must differ on the live site, checks the result, and writes it to a separate folder. It never changes the dev files, and it never touches `data/tree.json`.

## What it does when you run it

1. **Reads the four files** from the dev repository: `tree.html`, `style.css`, `index.html` and `worker/worker.js`. It stops if one is missing. It keeps each file's own line endings (CRLF or LF).
2. **Swaps the five dev values in `tree.html` for the live ones:**
   - the repository name `itoo-kram-vessu-dev` becomes `itoo-kram-vessu`
   - the Worker address `itoo-suggestions-dev…` becomes `itoo-suggestions…`
   - the three browser storage names (`itoo-dev-admin-token`, `itoo-dev-admin-key`, `itoo-dev-member`) lose the "dev"

   Each dev text must appear exactly once. If it appears zero times or twice, the script stops and writes nothing. That means a line was edited by hand, or the file is not the dev version.
3. **Removes the dev colour (blue)** from `tree.html` and `index.html`. It deletes the `<style id="dev-colour">` block and sets the live theme colour (`#C44716` for the tree, `#A53410` for the welcome page).
4. **Counts what changed.** Exactly 5 lines of `tree.html` must differ from the dev file: 3 lines hold the five values and 2 lines hold the colour. Any other number and it stops. The `VERSION` line is the same on dev and live, so it never counts as a change.
5. **Checks the live files for problems:**
   - no leftover dev text anywhere (`-dev`, `itoo-dev-`, `dev-colour`, `#1F66B0`)
   - nothing that looks like a GitHub token (`github_pat_…`, `ghp_…`)
   - `tree.html` has exactly one of each of the five lines, and each has the live value
6. **Writes the files**, but only with `--write`. They go into `live-build/`. It refuses to write if that folder already holds other files, so it cannot overwrite something by accident.

## The three commands

| Command | What it does |
|---|---|
| `python tools/make_live.py` | Dry run. Shows the five changes, runs the checks, writes nothing. |
| `python tools/make_live.py --write` | Writes the four live files into `live-build/`. |
| `python tools/make_live.py --check <live folder>` | Runs the same checks on a folder, for example the live repository, before you push. |

Options: `--source DIR` (the dev folder, default is the folder above `tools/`) and `--out DIR` (where to write, default `live-build/`).

## Steps for a release

1. In the dev repository folder, run the dry run and read the output.
2. Run `python tools/make_live.py --write`.
3. Copy the four files from `live-build/` into the live repository folder. Nothing else, and never `data/tree.json`.
4. Run `python tools/make_live.py --check <live repository folder>`. It must say OK.
5. If `worker/worker.js` changed, paste it into the live Worker in Cloudflare (Edit code, Deploy) first.
6. Pull, commit and push the live repository.

Make sure `live-build/` is in `.gitignore` in the dev repository so it is never committed.

## What it does not protect against

- It does not check that the site works. Only the values and secrets are checked, so the hand checks in `MANUAL_TESTS.md` are still needed.
- It does not look at `data/tree.json`.
- It does not update the Worker in Cloudflare. That step is yours.
- It needs no keys, tokens or codes.
