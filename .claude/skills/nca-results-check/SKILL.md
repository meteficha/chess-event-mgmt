---
name: nca-results-check
description: Weekly check of NCA League results for the Records Secretary - finds missing, unverified or unlocked results, breaches of the 150-point rule (C6, C7), tied players (C4), defaults above the bottom board (D3a), defaulted matches, missing ratings and new players, and works out the corrected score. Use when asked to check this week's results, find penalties to apply, or see which results are late.
argument-hint: "[days to look back for new players]"
---

# Check the league results

1. **Download the current results**, from the repository root. Always do this:

   ```bash
   python3 scripts/lms.py
   ```

   It prints the season folder. If it reports a missing or rejected key, show the user the
   "Secrets" section of `README.md`. Never ask for the key in chat.
2. **Run the check.** Add `--previous` if last season's folder exists in `data/nca/lms/`;
   otherwise returning players are listed as new.

   ```bash
   python3 scripts/results_check.py data/nca/lms/<season> --previous data/nca/lms/<last season>
   ```

   New players and rating changes cover the last 14 days; use `--days N` if the last check
   was longer ago. Breaches always cover the whole season.
3. **Look for an LMC decision** on each penalty to apply, in `data/` or the user's email if
   you can search it. The script can't know that a penalty was cancelled.
4. **Reply** with what needs doing, most urgent first: penalties to apply (match, rule, old and
   new score), points to check by hand, missing results, results to lock, postponed matches, new
   players. Mention penalties already applied only as a count. If nothing needs doing, say so
   in a line.
5. **Offer to draft the messages**, using the templates in `roles/nca/records-secretary.md`.
   Don't send anything unless the user asks.

## What to know

- The Records Secretary decides. Present each breach as a finding to confirm on the LMS match
  page, including its comments. The LMS key is read-only, so changes are made by hand there.
- "CHECK BY HAND" means that the data can't settle it. For the 150-point rule, ask the captains
  whether the opponents defaulted the board **before** the start.
- Rule C4 is counted over all the club's higher teams together. The report lists the matches
  counted; say so if they are for different teams, as captains may read the rule differently.
- The rules don't say whether several breaches in one match each cost half a point. The script
  assumes that they do. Point it out when it matters.
- Not checked: exchanged team lists (B11, B14), consent (C8), and where a new player lives (C5c,
  from 1 January).
- The report contains player names. Keep any saved copy in `data/`.

How each check works is explained at the top of `scripts/results_check.py`.
