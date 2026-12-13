---
name: nca-fixtures
description: Build the NCA League's fixture list for a new season with the League Secretary - collect the clubs' entry forms and the LMC's divisions, find requests that can't be met, solve, check, report, and apply the clubs' feedback with as few changes as possible. Use when asked to make, check, compare or revise a season's fixtures, add a late team or handle a withdrawal before the season, find another date for a match in a draft, or make the LMS import files.
argument-hint: "[season]"
---

# Build the season's fixtures

Work in `data/nca/fixtures/<season>/`. Run `python3 scripts/fixtures.py --help` for the commands;
the top of `scripts/fixtures_setup.py` explains `setup.toml`.

1. **Collect.** Find the LMC's **final** table of divisions (earlier versions stay in circulation)
   and every club's entry form, in `data/`, in files the user gives you, or in their email if you can
   search it. Read the original forms, including scans and photos as images, and not just someone's
   summary sheet: summaries have had wrong nights and missing dates. Write `setup.toml`, with the
   source of each request in `why`.
   - `must = true` for what a club can't do (venue closed, limits, dates to avoid). `must = false` for
     "ideally", "if possible", "prefer" and "avoid".
   - Is a date about the venue (`side = "home"`), or about the players (both)? Which teams?
   - Vague dates, such as "school holidays", need exact ones. Look them up and say so.
   - Don't put names or contact details of people in the file.
2. **Confirm. Stop here.** Run `setup` (with `--lms` and last season's `fixtures.tsv`, to check the
   team names). Show the user one line per club, everything under IMPOSSIBLE and PLEASE CHECK,
   your doubts, and every request that no rule covers, to check by hand. Offer a message to each club
   with its own line. Correct the file until the user agrees.
3. **Rank the preferences. Stop here.** Show the default order and ask whether the LMC wants
   another. Changing it after the first draft changes every date.
4. **Solve** in the background: 5 minutes for a first draft. Compare the result with last season's
   list if the divisions are alike. If musts are still broken, try 15 minutes; then say which
   requests collide and ask which to relax.
5. **Report** and go through it with the user: musts, scorecard, requests not met and why. Draft the
   covering message with a reply date. The user sends it.
6. **Apply feedback.** Once a draft has gone to the clubs, always use `--keep` with that draft.
   - To suggest dates, use `move`. Include what each date would cost both teams.
   - For an agreed date, add a `fixed date` rule. For a new restriction, add it to the club. Then
     `solve --keep ... --minutes 1`, and show the changes, including the knock-on ones.
   - For a new or withdrawn team, edit the division first. Nothing else should need to move.
   - A completely new list is only for when the user accepts that every club must check it again.
   - Then `report --previous` with the draft that the clubs last saw.
7. **Finish.** Run `check` on the final file, even if it was edited by hand. The LMS files for the
   Records Secretary are in the report's `lms` folder. Add the folder to `data/CATALOGUE.md`.

## What to know

- Only say that a rule is met if `check` says so. Never edit a draft without checking it again.
- The solver uses all the time it is given, so there is no good moment to stop it early.
- `check` can only be as right as `setup.toml`. Wrong input has caused more trouble than the solver.
- If you change the solver, don't let `fixtures_check.py` use any of its code.
- The League Secretary decides. Their own club's requests get no special treatment.

The wider process, with templates, is in `roles/nca/league-secretary.md`.
