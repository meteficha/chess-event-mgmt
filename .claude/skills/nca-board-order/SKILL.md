---
name: nca-board-order
description: Suggest who should play a team's next NCA League match and in which board order, from a list of available players, using ratings, the 150-point rule (C6, C7), ties to higher teams (C4) and each player's balance of White and Black. Use when a captain wants to pick a team, set or check a board order, or balance colours for a match.
argument-hint: "[team] [available players]"
---

# Suggest a board order

1. **Get the team and the available players.** The team needs its number, such as
   "Castle 2". Ask for whatever is missing. Assume the next match unless told otherwise.
2. **Download the current results**, from the repository root:

   ```bash
   python3 scripts/lms.py
   ```

   It prints the season folder. One download is enough for several questions in a row. If it
   reports a missing or rejected key, show the user the "Secrets" section of `README.md`.
   Never ask for the key in chat. If you have to use an older download, say how old it is.
3. **Run the script**, with one quoted argument per player:

   ```bash
   python3 scripts/board_order.py data/nca/lms/<season> "Castle 2" "Ann Rook" "Bo Pawn"
   ```

   - Add `--date YYYY-MM-DD` for a match other than the next one.
   - Add a rating for someone who hasn't played for the club this season:
     `"Cy King=1500"`. Ask the captain for it; don't guess. It should be the player's Match
     Rating (see the appendix to the league rules).
   - If a name isn't found or fits several players, the error lists the club's players.
     Use an obvious match, such as a short form of a first name, and say so. Otherwise ask.
4. **Reply** with the match, the preferred order as a table (board, colour, player, rating),
   and one or two sentences on why. Then list the alternatives briefly, with
   what each one gives up. Pass on every note and warning, including anyone who would become
   tied to the team.

## What to know

- With more players than boards, the script picks the highest rated. That is only a starting
  point: the captain may prefer to share games out. Rerun it with exactly the players they
  want.
- `Whites-Blacks` is +2 for someone who has had two more Whites than Blacks. Games for all of
  the club's teams count, but not defaults.
- The script's suggestions obey rules C4, C6 and C7. It can't check whether someone is playing
  for another team that evening (C2), or the rules on new players (C1, C3, C5). Mention
  these only when they matter.
- Don't suggest an order of your own without checking the 150-point rule against **every**
  higher board.
- The suggestions contain player names. Keep any saved copy in `data/`.

How orders are ranked is explained at the top of `scripts/board_order.py`.
