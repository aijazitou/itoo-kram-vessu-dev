# Manual tests

Checks the owner does by hand, on real devices and the real services. The simulated browser cannot do these. The full list that is run on every change is in `TESTING.md`. This file is the short version for periodic checks.

Test the dev site before a release. Use the live site for the quick check. Tick each item or note what failed.

## A. Quick check (about 10 minutes, as often as you like, live site)

As a visitor on a phone:

- [ ] The welcome page opens, and "View the family tree" is visible without scrolling.
- [ ] The button opens Mugi Itoo's page.
- [ ] Only the tree box scrolls sideways. The page itself does not move sideways.
- [ ] Tap a child, then tap the leaf button. You return to Mugi Itoo.
- [ ] The Back arrow works.
- [ ] In the list, each name has a grey line: Parents, Parent, Husband or Wife (nothing if none is known). Long names wrap and nothing scrolls sideways.
- [ ] On the person page there is no search bar. The search icon in the top bar opens the list with the search box on top. Search finds a person (try part of a name).
- [ ] No birth year, death year or age is visible anywhere.
- [ ] The menu shows exactly: Sign in, How are we related?, Family quiz, Recently added people, Find myself, About this site, then "Version" and the current number (and "Save as an app" first when it is not installed).
- [ ] Under the bio there are three buttons in this order: Family quiz (gold), Share on WhatsApp (green), Edit (blue). The Edit button opens a menu with no Delete and no photo button.
- [ ] "Family quiz" on a person's page opens the quiz, and closing it returns to the same person.
- [ ] "Share on WhatsApp" opens WhatsApp with the name and link. Tap the link on another phone: the same person opens.
- [ ] "What’s new" opens, reads well, and its dot goes away and stays away after a reload (admin only).

## A2. Who are you? (dev site, real phone)

- [ ] Open the tree from the welcome page in a new private window: the question "Who are you?" opens. Type part of your name: only people whose own name matches are listed.
- [ ] Tap yourself: your page opens. Close the browser tab, open the site again: it opens on you. The leaf button goes to you.
- [ ] Menu: "Find myself (your name)" and "Go to Mugi Itoo" are there. "Go to Mugi Itoo" opens him. "Forget my choice" brings the leaf button back to Mugi Itoo.
- [ ] A new private window, open a WhatsApp share link: the shared person opens and no question. Open the site again without the link: the question opens.
- [ ] Not now: never asked again in that browser.
- [ ] Member: choose yourself on the phone, then sign in with the same code on a laptop with no choice: it opens on you. Sign in on a phone that had another person chosen: it changes to yours.

## A3. New in the tree (dev site, real phone and real GitHub)

- [ ] As admin, add a person. In `data/tree.json` on GitHub that person has `"added"` with today's date and nobody else has one.
- [ ] Edit an old person's bio: no `added` appears on them.
- [ ] On a second phone (visitor): after about two minutes the menu button shows a gold dot. Menu: "New in the tree" lists the person with "Added today". The dot goes when the list is opened and stays gone after closing the tab.
- [ ] The person has a "New" tag in the list of everyone, and the name still fits on a small phone.
- [ ] Approve a member's or guest's "add" suggestion: the person gets the date and shows in the list.
- [ ] Add another person: the dot comes back on the second phone.

## A4. Edit window stays open (dev site, real phone and laptop)

- [ ] Tap Edit, Edit details, type in the Bio, then tap the dark area outside the window: it stays open and the text is still there. Same for Add spouse and Add offspring forms.
- [ ] On a laptop, press Esc in the edit window: it stays open.
- [ ] Cancel closes it. Save (or Send for approval) closes it after a successful save.
- [ ] Drag the title bar of the edit window (mouse on a laptop, finger on a phone): the window moves and the page behind is readable. It stays on top. It can't be dragged so far that the title bar leaves the screen. The × button still works and does not start a drag.
- [ ] While it is moved, tap a Father/Mother/Spouse field: the picker opens on top. Close the edit window and open it again: it is back in its usual place.
- [ ] On a phone, scrolling the form inside the window still works (only the title bar drags).
- [ ] Tap outside a picker (the list of people) opened from the edit window: only the picker closes, the edit window stays.

## A5. Family quiz (dev site, real phone, real data)

- [ ] Menu: "Family quiz" opens a window with "Start the quiz". The questions make sense to a family member: read all ten of one round and note any that are confusing, unfair or wrong.
- [ ] No question shows a year, an age or a place.
- [ ] The four answers never look alike (no two Ahmads, no Mohd and Mohammad together).
- [ ] Tap a right answer: green with a tick. Tap a wrong one: red with a cross and the right one is green, with the letter named.
- [ ] Finish a round: the score, "Share on WhatsApp" opens WhatsApp with the score and the link, "Play again" gives ten different questions.
- [ ] Play 3 rounds in a row: no question comes twice.
- [ ] Rename a person (as admin) and wait about two minutes: on a second phone, reload and play until that person comes up (or use a question about their relatives): the new name shows.
- [ ] Next day: play again. The start screen says "Streak: 2 days in a row". Skip a day: the streak is gone.
- [ ] Close the tab half way and open the quiz again: it starts from the start screen.
- [ ] The Kashmiri words in the questions match what the family says.

## B. Real device and layout (before each release, dev site)

- [ ] Phone: the page fits the width, long names wrap, the bio wraps, buttons are easy to tap.
- [ ] Turn the phone sideways and back: the tree line still starts under the selected person.
- [ ] Laptop: the list is on the left, the person on the right, and the header is compact.
- [ ] Muzaffar Rasool Itoo: the line to the children starts under him and his spouse.
- [ ] A person at each end of a long row of siblings: the same line check.
- [ ] A family with many brothers: open a younger brother. The tree shows him (selected, in the middle or at the right edge), not the eldest.
- [ ] Ismail Itoo or Karim Itoo show "First wife" and "Second wife" in gold frames.
- [ ] The browser console shows no errors (laptop).

## C. Admin and saving (needs real GitHub, dev site)

- [ ] A wrong token is refused. A correct token signs in.
- [ ] Add a son or daughter, check the commit appears on GitHub, then delete them. Two commits in total.
- [ ] Add a spouse, and check the link is on both people.
- [ ] Saving with an empty year of birth is refused.
- [ ] Delete a person who is the only parent of a child: it is refused and names the child.
- [ ] After about two minutes, a second phone (visitor) shows the change.
- [ ] Two devices: sign in as admin on the phone and on a laptop. Open the tree on both. Add a person on the phone. Without reloading, add a different person on the laptop. Both people are in GitHub (check the file), and the laptop shows the phone's person.
- [ ] Two devices: change the same person's bio on both. The second save is refused with a plain message, and the first device's text stays.
- [ ] Leave the laptop tab in the background, save from the phone, return to the laptop tab: it shows the phone's change.
- [ ] Turn off the internet and save: a clear error appears, and the next save retries.
- [ ] Download a backup file works, and it opens as readable text.
- [ ] Sign out of admin hides the edit buttons.

## D. Members and the Worker (real Cloudflare, dev site)

- [ ] Create a member code and sign in with it on another phone.
- [ ] Not signed in (a private window), tap Edit, change a bio, send. It asks for a name, says “Sent for approval”, and the tree and GitHub are unchanged.
- [ ] The gold dot shows on your menu button, and Review suggestions shows it as “Guest: name”. Approve it: one commit. It is not counted in Approved suggestions.
- [ ] Cancel in the name box sends nothing. The next suggestion uses the saved name without asking, and the message says “as <name>”. “Change my name” in the menu changes it.
- [ ] The member sees Edit but no Delete and no photo buttons. The Save button says "Send for approval".
- [ ] After a member sends a suggestion, the tree and GitHub are unchanged and a gold dot shows on your menu button.
- [ ] Send a suggestion with a very long bio. On a phone and on a laptop, scroll inside "Suggestions waiting" (the page behind must not move). Reject and Approve stay visible while you read the card.
- [ ] The bio shows "Suggested" first, then "Current", with no arrow.
- [ ] Approve makes one commit. Reject changes nothing.
- [ ] Remove the code. It stops working.
- [ ] A dev code is refused on the live site, and the other way round.

## E. Before copying dev to live

- [ ] `python tools/make_live.py --check <live folder>` says OK.
- [ ] No token, ADMIN_KEY or member code is in any file.
- [ ] If the Worker changed, it is pasted into the live Worker and deployed first.
- [ ] `VERSION` in `tree.html`, the release and the newest `CHANGELOG.md` entry all match.
