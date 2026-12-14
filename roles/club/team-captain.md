# Team captain: what to do and how

**First draft, December 2026.** This guide is for captains of club teams in the
Nottinghamshire Chess Association (NCA) League. It covers only what the NCA asks of a
captain. Your club may give you other jobs, such as collecting match fees.

- **What the NCA requires** carries a reference: "Rule B13" is a
  [league rule](https://www.nottinghamshirechess.org/league-rules/) (2026-27 edition),
  "SO 5d" is a section of the League Management Committee (LMC)
  [standing orders](https://www.nottinghamshirechess.org/rules-regulations-minutes/), and
  "Constitution" is on the same page as the standing orders.
- **Handbook** marks guidance from the 2025-26 handbook's notes for team captains. Check
  the current handbook, as these notes change.
- **Everything else** is advice.

This is a summary, not a replacement for the rules, which can change every year.
Open questions are listed [at the end](#points-to-settle). Read this with the
[advice for every role](../general.md).

## Deadlines to remember

| What | Deadline |
|---|---|
| Tell the League Secretary and your division about a new captain, venue or contact details | Immediately (Rule B3) |
| Send a new player's details to the Records Secretary | With or before the result of their first match (Rule C5b) |
| Enter the match result | 3 days after the match (Rule B13) |
| Report a dispute to the League Secretary | 3 days after the match (Rule B13) |
| Agree a new date for a rearranged match | 14 days after the original date (Rule B15b) |
| Appeal against a penalty (made by the club) | 28 days after being notified (Rule D5) |
| Play matches between teams of the same club in one division | 31 January (Rule B4) |
| Finish all matches | 15 May (Rule B1) |

## Before the season

- [ ] Read the league rules and keep a copy (Handbook).
- [ ] Check your team's fixtures, and your own contact details in the handbook.
- [ ] Make sure you can log in to the
      [ECF League Management System (LMS)](https://lms.englishchess.org.uk/lms/organisation/680).
      The Records Secretary can give you access (Handbook).
- [ ] Find out which players are available, and who can step in as a substitute.
- [ ] Check that each player has consented to the use of their personal data. This is
      needed before they play (Rule C8).
- [ ] Agree a Match Rating for each player with your club. It goes in with the player's
      first result and normally stays the same all season (rules appendix).
- [ ] Ask your club how it handles ECF membership. The club may be charged for regular
      players who don't have the right level (Handbook).

## Picking the team

A match has **5 boards in the top division and 4 in all others** (Rule B10).

| Check | Rule |
|---|---|
| Each player is a genuine member of your club | C1 |
| Nobody plays two games on the same evening, counting wins by default | C2 |
| Nobody has played for another club in the league this season, unless the LMC allows it | C3 |
| Nobody is tied to a higher team: after being listed three times in total on board 1 or 2 for higher teams, a player can't play for a lower one. Only boards played or won by default count | C4 |
| New players' details have been sent to the Records Secretary | C5 |
| From 1 January, new players live, work or study in Nottinghamshire or have played in the league before. Otherwise, the Records Secretary must agree | C5c |
| Nobody is rated more than 150 points above anyone on a higher board | C6, C7 |

**To see who is tied to which team**, the `nca-tied-players` skill in this repository makes
a table for your club from the results on the LMS. **To choose a board order**, the
`nca-board-order` skill suggests one that follows the 150-point rule and balances each
player's Whites and Blacks.

**Example of the 150-point rule.** If board 1 is rated 1600, nobody below may be rated
above 1750. Compare each player with **every** higher board, not just the next one up.
Substitutes are checked in the same way (Rule C7).

**For a new player**, send the Records Secretary their rating code and rating, the clubs
or counties they have played for, their date of birth (juniors only), and confirmation
that the club holds their written consent (Rule C5a). If the rating has to be estimated,
ask before the first game (rules appendix).

**If you are short of players**, leave the **bottom** boards empty. Defaulting a board
above the bottom one brings an extra penalty (Rule D3a). With fewer than half your
players you default the whole match (Rule B8), so you need at least 3 of 5, or 2 of 4.
Warn the other captain as early as you can.

## On match night

### Before the start

**Home captain:** have the boards, pieces and clocks ready by the agreed start time. If
they are late, the away team may have the lost time taken off your players' clocks, and
may claim any board not ready within 30 minutes (Rule B7). If you don't have enough
digital clocks, ask the away captain in advance to lend you some (Handbook).

**Both captains:**

1. Set the clocks to 65 minutes plus 10 seconds a move (Rule B9).
2. Exchange **fully completed** team lists before the start (Rule B11). A board with no
   name is defaulted (Rule D3c).
3. Check the colours: the away team has White on odd-numbered boards (Rule B11).
4. Remind players to switch off their phones. A phone may be on silent only if the
   opponent and the opposing captain agreed beforehand (Rule B12b).

The start time is the one set by the home club: 7.15, 7.30 or 7.45 pm. Both captains can
agree a different time (Rule B7).

### If a player is late or missing

A player who hasn't arrived within 30 minutes of the agreed start loses by default,
unless a qualified substitute is found by then. A substitute must be in the ECF rating
database or have played for the club this season (Rule B12c), and must meet the 150-point
rule (Rule C7).

### During the games

- **Don't interfere in any game, and stop others from doing so.** This includes captains,
  club mates, parents and spectators. Only the players may point out a flag fall, an
  illegal move or a problem with the equipment (Handbook). The LMC can impose any penalty
  it thinks fits, including changing the result (Rule D4).
- **If a clock is wrong,** the players pause it and tell the home captain, who has it
  corrected or replaced (Handbook).
- **If a phone rings,** the opponent gets two extra minutes the first time. The second
  time, the player loses, or draws if the opponent has no legal way to win (Rule D3b).
- The FIDE Laws of Chess apply, with the exceptions in Rule B12.

### Before you leave

- [ ] Agree the result of every board with the other captain.
- [ ] Both captains sign the scorecard (Handbook). Take a photo, and keep it until the
      season ends.
- [ ] If there is a disagreement, try to settle it calmly. If you can't, write down what
      happened and who saw it.

## After the match

1. **Enter the result on the LMS within 3 days** (Rule B13). Each captain must do this.
2. **If you claim a win by default, include your full team list** (Rule B14). Without it,
   the match counts as a default by both teams (Rule D2b).
3. **If your team defaulted the match, send a written explanation** to the League
   Secretary or Records Secretary (Rule B8).
4. **Report any dispute to the League Secretary within 3 days** (Rule B13). Say what
   happened and what outcome you want, and attach the scorecard. The LMC decides
   (SO 2a).

## Moving a match

1. Tell the other captain, and ask the League Secretary for permission. You need a
   **compelling reason** (Rule B15a).
2. Once it is approved, agree a new date with the other captain and tell the League
   Secretary, no later than **14 days after the original date** (Rule B15b). If you can't
   agree in time, the League Secretary may choose the date and, if needed, the venue
   (SO 5d).

Don't treat the match as moved until the League Secretary approves it. It is quickest to
agree the new date first, using this
[checklist](../general.md#choosing-a-new-date-for-a-match), and send everything in one message:

> **Division:** 4\
> **Match:** Riverside 2 v Castle 3\
> **Current date:** Monday 1 February 2027\
> **Proposed date:** Monday 8 February 2027\
> **Reason:** Our room is not available on the current date.\
> **Agreed by:** both captains (see the messages below)

## Penalties at a glance

| What went wrong | Penalty |
|---|---|
| Defaulting a match | 2 match points and a £20 fine (Rule D2a) |
| Not announcing a change of captain, venue or details (B3) | Same |
| Playing same-club matches late or in the wrong order (B4) | Same |
| Not following the process for moving a match (B15a) | Same |
| Claiming a default win without a full team list (B14) | Both teams default (Rule D2b) |
| Ineligible player, or breaking the 150-point rule (C2 to C7) | Any game points the player scored, plus half a point, go to the opponents (Rule D3a) |
| Defaulting a board above the bottom one | Same half-point transfer (Rule D3a) |
| No name on the team list for a board (B11) | That board is defaulted (Rule D3c) |
| Smoking in the playing area | Loss of the game (Rule D3d) |

Your club can appeal through the League Secretary within 28 days. It must explain why the
problem was not reasonably within its control (Rule D5).

## Having a say in the rules

Team captains can propose or second changes to the league rules. The proposer and seconder
must be from different clubs, and changes are only made at the Rules Revision Meeting, held
by 10 June (Constitution).

## Who to contact

| About | Contact |
|---|---|
| Moving a match, disputes, change of captain or venue | League Secretary |
| New players, ratings, LMS access | Records Secretary |
| Entering another team | Your club secretary, who asks the League Secretary (Rule B2) |
| A concern about a child or vulnerable adult | NCA Safeguarding Officers; in immediate danger, call 999 |

Current names and addresses are in the handbook and on the
[NCA website](https://www.nottinghamshirechess.org/officers/).

## Points to settle

The rules don't say, or aren't clear, on these points:

1. **Both captains entering results.** Rule B13 says "each" captain must submit the result.
   Does the second captain need to do anything if the first has already entered it?
2. **Late results.** There is no stated penalty for missing the 3-day deadline.
3. **Signed scorecards.** The handbook asks for them, but the league rules don't.
4. **Interference.** Rule D4 doesn't define it. This draft uses the 2025-26 handbook's
   wording, which should be checked against the 2026-27 explanation for captains.
5. **Being tied to a higher team.** Rule C4 counts appearances on boards 1 and 2 "for any
   team(s)". This draft takes that to mean teams higher than the one the player would be
   joining.
