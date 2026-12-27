# Dev and live copies, releases and rollback

Read this only when releasing, copying to live or rolling back. No keys, tokens or codes are written here.

## The two copies

| | Dev | Live |
|---|---|---|
| Repository | `itoo-kram-vessu-dev` | `itoo-kram-vessu` |
| Site | `https://aijazitou.github.io/itoo-kram-vessu-dev/` | `https://aijazitou.github.io/itoo-kram-vessu/` |
| Cloudflare Worker | `itoo-suggestions-dev` (`https://itoo-suggestions-dev.nvr4getmi.workers.dev/`) | `itoo-suggestions` (`https://itoo-suggestions.nvr4getmi.workers.dev/`) |
| KV namespace (binding `KV`) | `itoo-suggestions-dev` | `itoo-suggestions` |
| GitHub token | limited to the dev repository | limited to the live repository |
| Admin key (`ADMIN_KEY`) | different from live | different from dev |
| Colour | blue | autumn |

- Five values in `tree.html` differ. Dev: repository `itoo-kram-vessu-dev`, `WORKER_URL` of the dev Worker, `TOKEN_KEY='itoo-dev-admin-token'`, `KEY_KEY='itoo-dev-admin-key'`, `MEMBER_KEY='itoo-dev-member'`. Live: the same without `-dev`. `OLD_KEY` is the same in both.
- The storage names differ because both sites share one web address, and so one browser storage.
- `SITE_ORIGIN` in both Workers is `https://aijazitou.github.io` (no path).

## Copying dev to live

`photos/` is never copied: like the data, each repository keeps its own.

Only `tree.html`, `quiz.js`, `style.css`, `index.html`, `install.js`, `manifest.webmanifest` and `worker/worker.js` are copied. The `icons` folder is not: each repository keeps its own. If a picture ever changes, copy it by hand (live home screen icons come from `icons/live/`). Never copy `data/tree.json` between the repositories. Live data may be copied into dev when a task needs it, never the other way. The five values are never edited by hand.

1. In the dev folder, run `python tools/make_live.py` (dry run, writes nothing).
2. Run `python tools/make_live.py --write`. The six live files appear in `live-build/`.
3. Copy those files into the live repository folder, keeping the `worker` folder.
4. Run `python tools/make_live.py --check <live repository folder>`. It must say OK.
5. If `worker/worker.js` changed, paste it into the live Worker in Cloudflare and deploy it first. The new site works with the old Worker only for members: guests would get an error until the Worker is updated.
6. Pull, commit and push the live repository.

The script stops without writing if a dev value is missing or edited, if dev text or something like a token is left in a live file, or if the output folder holds other files.

## Releases

- A release is a GitHub release with a tag, for example tag `v2.4.0`, title `v2.4.0: Short feature name`, label None. Notes: copy the entry from `CHANGELOG.md`.
- Create it from `main`, at a commit where the site opens and shows everyone, and only after the hand checks pass.
- Before each release, use "Download a backup file" and keep it privately on the computer (not in a repository), named like `tree-backup-v2.4.0-2026-12-06.json`.
- A release is for the code. The family data is never rolled back with it.

## Rollback

- Code: copy back only those seven files, then commit and push. With Git: `git checkout v2.4.0 -- tree.html quiz.js style.css index.html install.js manifest.webmanifest worker/worker.js`. Never reset or revert the whole repository, because that also rolls back the family data.
- Worker: paste that release's `worker/worker.js` into Cloudflare (Edit code, then Deploy). Cloudflare also lists earlier deployments.
- Data: open `data/tree.json` on GitHub, choose History, open the last good version, copy its Raw text and commit it as `data/tree.json`.




`cd D:\Personal\Kashmiri\itoo-kram-vessu-dev`
`python tools/make_live.py`
`python tools/make_live.py --write`
`python tools/make_live.py --check D:\Personal\Kashmiri\itoo-kram-vessu`
