---
name: nca-tied-players
description: Make a table showing which of a club's players may play for which of its teams in the NCA League under rule C4 (players tied to a higher team after three matches on boards 1 or 2). Use when a captain asks who is tied, who can play or substitute for a team, or wants the rule C4 or eligibility table for their club.
argument-hint: "[club name]"
---

# Who is tied to which team (rule C4)

1. **Find the club.** Use the name given with the request. If there is none and the
   conversation doesn't make it clear, ask.
2. **Download the current results**, from the repository root. Always do this, as the
   table must include the latest matches:

   ```bash
   python3 scripts/lms.py
   ```

   It prints the season folder. If it reports a missing or rejected key, show the user the
   "Secrets" section of `README.md`. Never ask for the key in chat. Don't quietly use an
   older download; if the user wants to use one, say how old it is.
3. **Make the table**, with the season folder just printed:

   ```bash
   python3 scripts/tied_players.py data/nca/lms/<season> "<club>"
   ```

   This writes an HTML table and a `.txt` copy in the season folder. If it says that several
   clubs match, ask which one.
4. **Update `data/CATALOGUE.md`** if it doesn't list these files yet.
5. **Show the HTML file to the user**, and read the `.txt` file to answer questions (`X`
   means barred). In the reply, give the download time, how many players are tied, and
   any warning about missing results.

## What to tell the user

- Only rule C4 is checked. A player who isn't greyed out can still be ineligible, for
  example under the 150-point rule (C6, C7) or the limit of one game an evening (C2).
- The table only knows about results entered on the LMS. Captains have three days to enter
  them, so ask about very recent matches.
- Rule C4 doesn't say how to combine matches for different teams. The script bars a player
  from a team after three matches in total for the teams above it. If someone's
  status depends on this, suggest checking with the Records Secretary.
- The table contains player names. Keep it in `data/`, and don't publish it unless the user
  asks.

How matches and weeks are counted is explained at the top of `scripts/tied_players.py`.
Check it against the current rules if rule C4 changes.
