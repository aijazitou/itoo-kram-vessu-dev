# Rules about people

Adding and linking people, the connection rule, years, deleting, and names. The general rules are in `PROJECT_RULES.md`.

## Adding and linking

- The only ways to add someone are Add spouse and Add son or daughter in the Edit menu. They fill in the family links automatically. Spouse links are always two-way.
- There is no "Add parent", no "Add brother or sister" and no "+ Add a person" button. A father or mother is never added as a new person.
- Both open one search box. Typing matches any part of a name. In every list only the person's own name is matched, never the father's or mother's. Each person is listed with "Son of …" or "Daughter of …" (a person with no parents listed shows "Wife of …" or "Husband of …"). No birth years or places are shown.
- Tapping a person already in the tree links them at once, without asking for a name or a year of birth. The last button, "+ Add '<typed name>' as a new person", opens the full form with the name filled in. A new person still needs a year of birth.
- Spouse list hides: the person, all their ancestors and descendants, their brothers and sisters, their current spouses, and people of the same gender. There is no warning for cousins: marriage between cousins is allowed. A new spouse can be from another family. A new spouse's own parents, brothers and sisters can never be added: they appear only through the spouse link.
- Choosing a spouse who already has a spouse, or for a person who already has one, asks for confirmation before adding an additional spouse.
- A son or daughter can be added to a father or to a mother. A new child gets this person as a parent, plus this person's spouse as the other parent if there is exactly one. With more than one spouse the site asks who the other parent is, or "Not listed". With no spouse the child has only this one parent.
- The son or daughter list also offers existing children who have only one parent, when this person is that parent's spouse. Tapping a row only ticks it. Several can be ticked (or Select all) and added together with "Add N children". All are checked first; if one is refused, none is added and the message names the child. The admin gets one commit. A member sends one suggestion per child.
- The father and mother of one person must already be husband and wife: a mother can only be linked if she is already the spouse of the father. Add her as his spouse first. A person may have only a father or only a mother listed, and never more than one father and one mother.
- The Edit form uses the same search box for Father, Mother and Spouses. Once one parent is chosen, only that person's spouses are offered for the other. The Spouses list and the Father and Mother fields are not shown when adding a new spouse.
- Age rule: a parent can't be younger than their child. The same year is allowed. The check is skipped when either year is missing. The message does not show years. It is checked when linking, in the form, and when the admin approves. Only new or changed links are checked, so older entries can still be edited.
- Members and guests can link people too. This is sent as a "link" suggestion (no year needed). The admin approves it, and every rule is checked again against the current tree. A link that points to someone who is no longer in the tree can't be approved.

- Person page: an adopted person is shown with both sets of parents, and with those brothers and sisters who have the same parents, the same adoption and the same birth parents (none if the birth parents are not in the tree). A child of divorced parents is shown only with those who have exactly the same parents. Either one appears on a brother's or sister's page only if they share every parent shown there.
- Divorce: recorded on the couple (`ex`, two-way) with the admin's "Divorced" checkbox under the spouse in Edit. Neither page shows the other. Their children show both parents with grey lines and no gold frame. A former spouse can still be chosen as the other parent. A married-in person with no children can't be divorced: delete them. The old `apart` mark is converted on load.

## Adoption

- Adoption is recorded per parent (`adoptedBy`). The admin ticks "Adopted by this father/mother" in the child's Edit window, or ticks children in the parent's Edit window. A birth father or mother (`birth`, optional) can be added only for an adoptive parent. Unticking removes it. On a birth parent's page the child is tagged "Birth child"; on an adoptive parent's page, "Adopted child". Older `adopted` entries are converted on load.
- Only the admin records adoption. Members and guests can’t suggest it.
- Father and Mother are the parents who raised the person. A ticked “Adopted by” box needs that parent to be chosen.
- Unticking a child in the parent’s window removes that child’s birth father (for a man) or birth mother (for a woman).
- A birth father and birth mother must be, or have been, husband and wife. The same person can’t be both a parent and a birth parent.
- The age rule also applies to birth parents.
- Close family by birth or by adoption can’t be linked as spouses.
- Birth links count for the connection and delete rules.
- On the adopted person’s page, birth parents have their own box beside the parents.

## Date added

- A person added from now on gets `added`, the day they were added (`YYYY-MM-DD`, the admin's local date). It is set in one place, the save of a new person, so it holds for the admin adding someone, for a new spouse, and for approving a member's or guest's suggestion (the day of approval).
- Editing, linking, or adding a link between people already in the tree never sets or changes it. People who were in the tree before this feature have no date, and are never shown as new.
- A value that is not `YYYY-MM-DD` is ignored. The date is shown to everyone only as "Added N days ago" in "Recently added people".

## Connection rule

- The root of the tree is Mugi Itoo (p109). Everyone else must descend from him, or be a spouse who married in.
- A new person can only be a son or daughter of someone already in the tree, or a spouse of someone already in the tree.
- The form refuses to save a new person with no father, mother or spouse. The message says to open the relative's page, tap Edit, and choose Add son or daughter or Add spouse.
- No edit can leave anyone with no connection to Mugi Itoo (p109), whether it is the edited person or someone unlinked from them. Nobody who has parents can be left with none. A couple with children can't be unlinked: use "Divorced", or delete the children and then the person.
- The rule is checked twice: when the form is saved and again inside the save function. The Worker also refuses a new person with no parent or spouse, and an "add a parent" suggestion from an older version of the site can't be approved.
- The rule keeps strangers from being added as stray entries. It does not check whether a person really belongs to the clan; the admin's approval does that.
- "+ Add the first person" appears only when the tree is empty (which needs `SHOW_RESET_TOOLS` set to `true`) and needs no connection.

## Year of birth

- The year of birth is compulsory whenever a person is added or edited, by the admin or in a member's suggestion. It must be four digits and not in the future. Linking an existing person needs no year.
- If the exact year is not known, an approximate year is entered. The form says so, and explains that the year is never shown and is used only to keep the family in chronological order.
- The rule is checked in the form, inside the save function, and when the admin approves a suggestion (a suggestion with no year cannot be approved and must be rejected). The Worker also refuses a suggestion with no year, so the rule holds even with an old copy of the page.
- People who were added without a year are asked for one the next time they are edited.

## Deleting

- Only the admin can delete a person. Members and guests cannot. A deleted person is gone: there is no restore option.
- The admin is asked to confirm. The message says it cannot be undone.
- A person with children can't be deleted, even if the children have another parent. Delete the children first, then the person.
- A person can't be deleted if that would leave anyone with no connection to Mugi Itoo. Delete that person first (for example a married-in spouse).
- The same rules are checked in the Delete button and inside the delete function.

## Names

- Any spelling of the surname is allowed (Itoo, Yetoo, Yatoo, Eatoo and so on). There is no spelling check in the tests. Person IDs (for example `rayaan-rasool-yetoo-1110`) are internal, never shown, and are not renamed, because links depend on them.
- Muhammad variants are written "Mohd". Ghulam variants are written "Gh.". Abdul is written in full.
- "Begum" is added only to a woman who has no surname (for example Jana Begum). A woman who already has a surname keeps it (for example Inunnoor Rasool Itoo).
- Pet names and notes from the manuscripts go in the bio (for example "Known as Momi").
- Do not change existing names without the owner's approval. New entries follow this standard.

## Kashmiri names in "How are we related?"

The words were given by the owner. They are used in the answer and in the step list. The Kashmiri word comes first and the English is in brackets, for example "Petir (father's brother)". A relation with no Kashmiri word shows the English only. Who is speaking does not matter, and nor does elder or younger. They are in `blood()`, `inLawKs`, `spouseKs` and `relation()` in `tree.html`.

- Direct line: father Mol, mother Moj; son Nechuv, daughter Koor; grandfather Bidibab, grandmother Naien (both sides); grandson and granddaughter Zur; great-grandfather Badih Bidibab, great-grandmother Badih Naien; anyone further back Jad. Great-grandchildren and further down have no word.
- Brothers and sisters (half too): Boi, Beni.
- Father's brother Petir (wife Pechin); father's sister Pof (husband Pofuv); mother's brother Maam (wife Maamin); mother's sister Maas (husband Maasuv).
- First cousins: father's brother's child Pitur Boi or Pitir Beni; father's sister's child Poftur Boi or Poftir Beni; mother's brother's child Maamtur Boi or Maamtir Beni; mother's sister's child Maastur Boi or Maastir Beni. Boy ends in "tur", girl in "tir". Cousins a generation apart and second cousins and further: English only.
- Brother's son Baapethir, daughter Baavzi; sister's son Benthir, daughter Benz.
- Grandfather's brother and sister (either side): Bidibab sund Boi, Bidibab sund Beni. A grandmother's brother, and parents' cousins: English only.
- Husband Khaandaar, wife Khaandaarin; father-in-law Hehribab, mother-in-law Hash (either side); son-in-law Zaamtur, daughter-in-law Nosh; husband's brother Drui, husband's sister Zaam; wife's brother Hehar, wife's sister Saal; brother's wife Bayikakin, sister's husband Baimi; wife's sister's husband Sajuv; husband's brother's wife Dirikaakin; the parents of a son's wife or a daughter's husband Soni.
- No word given yet: co-wife (English only).
- The Family quiz uses the same words (`QZ_WORDS` in `tree.html`, and `MEAN` in `tools/tests/t_quiz.py`, typed again on purpose). When a word is added or changed here, change it in those two places too.
