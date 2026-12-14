# Tools

Dev repository only.

## Tests (`tools/tests/`)

Run the site in headless Chromium at phone (390 × 800) and laptop (1280 × 800) sizes. GitHub and the Worker are replaced by test copies, so nothing real is saved or sent. What they can and cannot check is in `TESTING.md`.

- `run_all.py`: runs all tests and gives a summary.
- `pt.py`: shared toolkit. Serves the repository folder on port 8765.
- `t_reg.py`: regression checks.
- `t_review.py`: the "Suggestions waiting" screen.

Setup, once:

```bash
pip install playwright
playwright install chromium
```

Run from the repository folder:

```PowerShell
cd D:\Personal\Kashmiri\itoo-kram-vessu-dev
```



```bash
python tools/tests/run_all.py
```

```bash
python tools/tests/run_all.py --verbose
```

Failed checks print as `FAIL <name>`. Screenshots go to `tools/tests/output/`.

## Building the live files (`make_live.py`)

The steps are in `DEPLOY.md`. Options: `--source DIR` (the dev folder) and `--out DIR` (output folder, `live-build/` by default).
