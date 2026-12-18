# Rules about saving, the admin and suggestions

The general rules are in `PROJECT_RULES.md`.

## Saving and admin

- Visitors can read the tree and send suggestions (as guests). They cannot save changes, delete, or use backups: those actions are hidden from them, and the code refuses them too.
- Only the admin can change the tree. The admin signs in from the menu by pasting a GitHub access token. The token is kept only in that browser (localStorage) and must never be written into any file, committed, or shared.
- The token should be a fine-grained token limited to this one repository, with "Contents: Read and write" only, and it should expire (for example after 90 days).
- Each save by the admin is one commit to `data/tree.json` on branch `main`, using the GitHub API. The admin reads the data through the API, so changes show at once. Visitors see them after GitHub Pages rebuilds, usually within a minute or two.
- A save never overwrites changes made from another device. The page remembers the version of `data/tree.json` it read and the people as they were then. Before saving it reads the file on GitHub. If the file is newer, it merges by person: a person only one side changed is taken from that side, and people added on either side are all kept. If the same person was changed differently on both sides, or a link points to someone who is no longer there, nothing is saved and the admin is told to reload and make the change again. A save that would leave less than half of the people of the file (when it has 20 or more) is stopped. An admin page that is not waiting to save reloads the tree when it is used again and the file has changed.
- If a save fails, the site says so and keeps retrying on the next change. The browser warns before leaving with unsaved changes.
- Photos are stored inside `data/tree.json` as small pictures (about 360 pixels). Keep them small. If the file grows past about 1 MB, move photos to separate files.

## Suggestions and approval

- Anyone can suggest changes. A member with a personal member code (given by the admin) is signed in and has a history. Anyone else is a guest. One code per member. The admin can remove a code at any time. A code works on any number of devices, by choice, to keep things simple. A code that has spread is reset. Reset code gives the same member a new code and keeps their history.
- Each approved suggestion counts as 1. The Worker keeps its title and approval date, privately. The title of an edit names the changed fields, never their values. Nothing else is kept. The admin sees all members. A member sees only their own.
- Guests can do everything a member can suggest, with no code. A guest must give a name (1 to 60 characters) the first time. It is kept in the browser and sent with each suggestion. The admin sees it as "Guest: name". The name is not checked, so the admin approves with that in mind. Approved guest suggestions are not counted and have no history.
- Guest limits, set at the top of `worker/worker.js`: 30 suggestions a day from one device (address), 150 a day from everyone, and 150 guest suggestions waiting at a time (300 waiting in total). When a limit is reached the guest sees a plain message to try later. The address is kept only as a short hash, for up to two days. The limits protect the free Workers KV write limit (1,000 a day), so that the admin can always review. A guest suggestion uses about 3 writes. If the Worker is not set up (`WORKER_URL` empty), guests cannot suggest.
- A member's "Who are you?" choice (one person id, or none) is kept by the Worker in the code's record (`/me`, `/me/set`, and `/check` returns it). It follows a code reset and is removed with the code. Guests keep theirs only in the browser. It costs one write when it changes.
- Members can suggest a new person, an edit of details, or a link between people already in the tree. They cannot delete anyone, load backups, or add photos. Photos are never sent with a suggestion; the admin adds them.
- A suggestion never changes the tree. It waits in a private list on Cloudflare (Workers KV) until the admin approves it. Only the admin can approve or reject. A suggestion that points to someone no longer in the tree cannot be approved. Guest and member suggestions are checked in exactly the same way.
- Approving applies the change in the admin's browser and saves it to `data/tree.json` with the admin's GitHub token. The Worker never receives that token. The Worker uses a separate secret, ADMIN_KEY, for the review list and member codes. A suggestion is kept (not deleted) if saving to GitHub fails during approval.
- The review screen shows years of birth and death to the admin. The history never keeps years.
- The review window scrolls inside itself, so a long suggestion never hides its buttons. Reject and Approve stay at the bottom of the window while a card is on screen. A changed bio is shown as "Suggested" (new) first, then "Current", without an arrow. Short fields show "old → new".
- Everything uses free plans only: GitHub Pages and Cloudflare Workers and KV. Do not add anything that needs a paid plan.
- The Worker's settings live in Cloudflare, not in the repository: the KV binding named `KV`, the variable `SITE_ORIGIN`, and the secret `ADMIN_KEY`. Never write `ADMIN_KEY` or any token into a file.
- If `WORKER_URL` in `tree.html` is empty, the site works without member features.
- If `worker/worker.js` changes, paste it into Cloudflare (Edit code, Deploy) before pushing the site. Pushing to GitHub does not update the Worker. The Worker must keep accepting what older versions of the site send.

## Ideas not built (only if needed)

- Move photos out of `data/tree.json` into separate files if the file grows past about 1 MB.
- Member codes with an expiry date, a "last used" date, or a limit on sign-ins.
- Phone notification when a suggestion arrives (for example ntfy.sh).
