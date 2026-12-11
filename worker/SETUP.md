# Setting up suggestions (Cloudflare, free plan)

This lets family members with a personal code suggest new people and changes. Nothing reaches the tree until the admin approves it in the site. Everything here uses Cloudflare's free plan. No card is needed as far as we know; if Cloudflare asks for one, stop and check first.

The Worker never sees your GitHub token. Approving a suggestion is done in your own browser, which saves to GitHub as before.

## 1. Pick your admin key

Think of a long phrase only you know, at least 20 characters, for example four unrelated words with a number. This is your **ADMIN_KEY**. It is not your GitHub token and not your Cloudflare password. Don't reuse a password.

## 2. Create the storage (KV)

1. In the Cloudflare dashboard, open **Storage & databases**, then **KV** (the name may differ slightly: look for Workers KV).
2. Choose **Create a namespace** and name it `itoo-suggestions`.

## 3. Create the Worker

Cloudflare's dashboard changes from time to time. These are the current steps; if a button has moved, look for the nearest match.

1. Open **Workers & Pages** and choose **Create application**.
2. Choose the starter that creates a plain Worker, usually called **Start with Hello World!** (under templates or "Workers"). Don't choose a Git or framework option for now.
3. Name it `itoo-suggestions` and choose **Deploy**. The sample code is replaced in the next step.
4. On the Worker's page, choose **Edit code** (top right).
5. Delete everything in the editor and paste the whole of `worker/worker.js` from the repository. Choose **Deploy**.

## 4. Connect storage and settings

In the Worker, open **Settings**, then:

1. **Bindings**: add a **KV namespace** binding. Variable name: `KV`. Namespace: `itoo-suggestions`.
2. **Variables and secrets**:
   - Add a plain **variable** `SITE_ORIGIN` with the address of your site without a path or trailing slash, for example `https://aijazitou.github.io`.
   - Add a **secret** `ADMIN_KEY` with your phrase from step 1.
3. Deploy again if Cloudflare asks.

## 5. Check that it runs

Open the Worker's address (it looks like `https://itoo-suggestions.<your-name>.workers.dev`) in a browser. You should see `{"ok":true}`.

## 6. Switch it on in the site

1. In `tree.html`, find the line that starts `const WORKER_URL=` and put the Worker address between the quotes. The dev and live addresses are listed in `DEPLOY.md`.
2. Commit and push, and wait for GitHub Pages to rebuild.

## 7. Start using it

1. Open the site, menu, **Admin sign-in**. Paste your GitHub token (if not signed in already) and your **Suggestions key** (the ADMIN_KEY).
2. Menu, **Member codes**: type a member's name and choose **Create a code**. Send them their code privately.
3. The member opens the site, menu, **Member sign-in**, enters the code, and can then tap the add and edit buttons. Their changes are sent for approval.
4. When something is waiting, a gold dot shows on the menu button. Menu, **Review suggestions** shows each one with **Approve** and **Reject**.

## Good to know

- Free limits (checked December 2026): 100,000 Worker requests a day, and KV allows 1,000 writes a day with 1 GB of storage. Far more than a family needs. If a limit is hit, only new suggestions fail until the next day. The tree itself keeps working, because it lives on GitHub.
- Unreviewed suggestions are removed automatically after 90 days.
- Each member can have up to 20 suggestions waiting.
- Photos are not accepted in suggestions. The admin adds photos.
- To stop a member, remove their code under **Member codes**.
- If you ever change the Worker code, paste the new version into **Edit code** and deploy.
