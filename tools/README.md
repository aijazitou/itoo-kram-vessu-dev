# Project scripts

Automated test scripts and live-build helper tools for `Qom-i-ITOO Vessu`.

## 1. Simulated-browser test scripts (`tools/scripts/`)

Automated checks that run the site in a headless Chromium browser at phone (`390 × 800`) and laptop (`1280 × 800`) sizes.

### Files

* `run_all.py`: runs all test scripts in order and reports a pass/fail summary.
* `pt.py`: shared toolkit. Serves the repository folder locally on port `8765` and mocks GitHub and the Cloudflare Worker so nothing real is committed or sent.
* `t_reg.py`: regression checks (welcome page, phone and laptop layouts, menus, privacy rules, adding/editing/deleting, member suggestions, admin approvals).
* `t_review.py`: checks for the "Suggestions waiting" review screen (scrolling, sticky Approve/Reject buttons, Suggested/Current bio layout).

### First-time setup

1. Make sure Python 3 is installed.
2. Install Playwright and its Chromium browser:

```bash
pip install playwright
playwright install chromium
```

3. Add `tools/scripts/output/` to `.gitignore` so test screenshots are not committed.

### Running the tests

Open a terminal in the root of the repository folder (the folder containing `tree.html`) and run:

```bash
python tools/scripts/run_all.py
```

To run a single test file on its own:

```bash
python tools/scripts/t_reg.py
python tools/scripts/t_review.py
```

### Output

* The terminal prints `FAIL <check name>` for any failed check, followed by a summary count and `ALL PASSED` if everything succeeds.
* Screenshots of the review window (`rv_phone_top.png`, `rv_phone_end.png`, `rv_laptop_top.png`, `rv_laptop_end.png`) are saved in `tools/scripts/output/`.

---

## 2. Building the live site (`tools/make_live.py`)

`make_live.py` builds the live release files from the dev repository (`itoo-kram-vessu-dev`). It swaps the five dev values to live values in `tree.html`, replaces the blue dev theme colour with the live autumn theme colour in `tree.html` and `index.html`, verifies the result, and copies `style.css` and `worker/worker.js` unchanged. It never touches `data/tree.json`.

*(Note: Add `live-build/` to `.gitignore` in the dev repository so generated build files are never committed.)*

### Step-by-step usage (from the dev repository root)

1. **Dry run (preview changes without writing files):**
   ```bash
   python tools/make_live.py
   ```

2. **Build the live files into `live-build/`:**
   ```bash
   python tools/make_live.py --write
   ```

3. **Copy files to the live repository:**
   Copy the four generated files (`tree.html`, `style.css`, `index.html`, and `worker/worker.js`) from `live-build/` into your local `itoo-kram-vessu` folder. **Never copy `data/tree.json`.**

4. **Verify the live repository folder before pushing:**
   ```bash
   python tools/make_live.py --check <path-to-live-repo>
   ```
   
   ```bash
   python tools/make_live.py --check D:\Personal\Kashmiri\itoo-kram-vessu
   ```
   
   Wait for `OK` before committing and pushing. If `worker/worker.js` changed, paste it into the live Worker in Cloudflare and deploy it first.

### Optional flags

* `--source DIR`: specify the dev repository folder (defaults to the folder above `tools/`).
* `--out DIR`: specify a custom output folder instead of `live-build/`.