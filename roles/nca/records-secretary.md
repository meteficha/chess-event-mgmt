# NCA Records Secretary: what to do and how

**First draft, December 2026.** This guide is for whoever holds the Records Secretary
role in the Nottinghamshire Chess Association (NCA) League, and for anyone covering it.

It combines two things, and tries to keep them apart:

- **What the NCA requires.** These points carry a reference: "Rule C5" is a
  [league rule](https://www.nottinghamshirechess.org/league-rules/) (2026-27 edition),
  "Appendix" is the rating guidance at the end of those rules, and "SO 6a" is a section of
  the League Management Committee (LMC)
  [standing orders](https://www.nottinghamshirechess.org/rules-regulations-minutes/).
- **What has worked in practice.** Everything without a reference is advice or current
  habit, not a requirement.

Rules can change every year, so check the current edition before relying on a rule number
here. Open questions are listed [at the end](#points-to-settle-with-the-lmc). Club names
and matches in the examples are made up.

Read this with the [advice for every role](../general.md).

## The role in brief

The Records Secretary and League Secretary share the day-to-day running of the league,
under the LMC (Rule A1). The Records Secretary looks after **results, players and
penalties**. The [League Secretary](league-secretary.md) looks after entries, fixtures and
disputes.

| Job | Reference |
|---|---|
| Check and publish match results, and compile the league tables | SO 6a |
| Tell teams about the penalties they receive | SO 6a |
| Deal fairly with results that were entered incorrectly | SO 6b |
| Receive the details of new players | Rule C5a |
| Agree to new players from outside the county after 1 January | Rule C5c |
| Agree to unusual rating estimates, and to any rating change in mid-season | Appendix |
| Receive written explanations of defaulted matches (or the League Secretary does) | Rule B8 |
| Vote on the LMC, as an automatic member | SO 3a |
| Set up teams, fixtures, players and logins on the ECF League Management System (LMS) | In practice |

**What the role can't do:**

- **Approve a fixture change.** That is for the League Secretary (Rule B15, SO 5d).
- **Reduce or cancel a penalty.** Only the LMC can (SO 2b).
- **Decide a dispute or an appeal.** The League Secretary collects the facts and the LMC
  decides (SO 2a, 5b).

When a request belongs to someone else, forward it the same day and copy in the sender.

## The year at a glance

| When | What to do |
|---|---|
| April – May | Suggest rule changes that would make checking easier; chase the last results. The season ends on 15 May (Rule B1) |
| May – June | Confirm the final tables; write a short report for the AGM |
| July | Once the LMC sets the divisions, create the new season's teams on the LMS, hidden for now |
| August | Ask for captains' details and create logins; import the final fixtures |
| 1 September | Make the fixtures live; reset last season's estimates; ask captains to check their players' ratings |
| September – October | The busiest time for new players and rating estimates |
| Every week, September – May | Check results, apply penalties, update fixtures |
| November | Late teams may be added (Rule B2), each with a batch of new fixtures |
| January | Rule C5c starts to apply to new players from 1 January. Same-club matches finish by 31 January (Rule B4) |

## Before the season

### Set up the LMS

1. Create the teams from the LMC's **final** table of divisions. Team numbers can shift when
   teams are added or promoted, so don't copy last year's.
2. Ask the League Secretary for the final fixtures as a CSV file, and **confirm that it is
   the final version** before importing it. Team names must match the LMS exactly.

   ```csv
   Event Name,Home Team,Away Team,Date
   Division 1,Riverside 1,Castle 1,2026-09-14
   ```

3. After importing, compare the number of matches in each division, and one team's full list,
   with the handbook.
4. Give each new captain a login. Ask for their full name with a middle initial, because
   names can clash.
5. Make the season visible when the League Secretary has announced the fixtures. Hide
   competitions that have finished.

Captains must change their own email address on the LMS; you can't do it for them. A wrong
address means that they miss your messages.

### Reset the ratings

When the ECF publishes the September list:

1. Remove last season's estimate for every player who now has a full rating.
2. Clear the other estimates too. Players who still have no full rating need a new one.
3. Write to all captains (see the [template](#start-of-season-message-to-captains)).

## Match ratings

Each player has one **Match Rating**, which normally stays the same all season. Use the first
of these that exists (Appendix):

1. the September **full** standard-play rating from the ECF
2. the latest full standard-play rating from the ECF
3. a FIDE or national rating, converted if necessary
4. the last published ECF rating, adjusted by up to 75 points either way
5. the club's estimate

If a club thinks that an old ECF rating is wrong by more than 75 points, it may use an estimate
only if you agree. It should ask before the player's first game (Appendix).

**Partial ratings count as unrated.** The ECF marks a rating based on fewer than 10 games with
a P. It can be far from a player's real strength. On the LMS, "A" or "K" after a rating means a
full rating and "L" means an estimate. Using a P-rating by mistake has been a regular cause of
board-order penalties, so check these players first.

**Estimates are a judgement, not a science.** Ask the captain how the player compares with
club-mates who have full ratings. If an estimate looks oddly low, ask whether the captain was
thinking of the old three-digit grades, and send the
[ECF conversion page](https://rating.englishchess.org.uk/help/conversion).

**Changes in mid-season** are only for exceptional circumstances (Appendix). These principles
keep decisions consistent:

- A genuine mistake can justify a change. A good or bad run of results doesn't.
- Refuse small changes. The 150 points in Rule C6 already allow for them.
- A change applies from the day you agree it, not to matches already played.
- Confirm it in writing to the captain, with the date, and update the LMS before the player's
  next match.

## New players

### What the club must send

With or before the result of the player's first match (Rules C5a, C5b):

- [ ] rating code and rating, or an estimate
- [ ] date of birth, for juniors only
- [ ] clubs or counties the player has played for
- [ ] confirmation that the club holds the player's written consent (Rule C8)

Encourage captains to send this **before** the match. You can then add the player to the LMS
list, and the captain can select them when entering the result. A name left in the comments
of a result is easy to miss.

### What to check

1. **Is it the right person?** Look the code up on the
   [ECF rating site](https://rating.englishchess.org.uk). Two players can share a name.
2. **Have they played for another club this season?** Only the LMC can allow that (Rule C3).
3. **Is it after 1 January?** The player must live, work or study in Nottinghamshire, or have
   played in the league before. Otherwise they need your agreement (Rule C5c).
4. **Is the rating full, partial or missing?** See [Match ratings](#match-ratings).

For Rule C5c, ask where the player lives and why they chose the club. A player joining the club
nearest to their home is the clearest case for agreeing. If it looks as though a strong player
is being brought in for the last few matches, ask the LMC. Keep a note of each decision and
your reason, so that the next one is consistent.

### If details are missing

1. Ask the captain, with a date to reply by.
2. If there is no answer, try the club secretary.
3. Warn them that a player used without these details breaks Rule C5, and that the penalty is
   in Rule D3a.
4. Don't let it run past the player's second match. The opponent's game may be waiting to be
   rated.

## Every week: results

Captains must enter the result within 3 days (Rule B13). The opposing captain should then
verify it.

The `nca-results-check` skill in this repository does most of steps 1 and 2 from the LMS data,
and works out the corrected scores. It can't see team lists, consent or LMC decisions, so
confirm each finding yourself. The `nca-weekly-report` skill emails the same checks, and can
run on a schedule.

### Step 1: find what's missing

- [ ] List the matches played more than 3 days ago with no result, and remind both captains.
- [ ] Before chasing, check whether the match was postponed or is in dispute.
- [ ] Remind away captains who haven't verified.

### Step 2: check each result

| Check | Rule | If it fails |
|---|---|---|
| Each team fielded at least half its players (3 of 5, or 2 of 4) | B8 | The match is defaulted (D2a) |
| A team that claims a default win gave a full team list | B14 | Double default (D2b) |
| Every board had a name on the exchanged list | B11 | That board is defaulted (D3c) |
| Empty boards are at the bottom | D3a | Half-point transfer |
| Nobody is rated over 150 points above anyone on a higher board | C6, C7 | Transfer (D3a) |
| Nobody played who is tied to a higher team | C4 | Transfer (D3a) |
| Nobody played twice in one evening, or for two clubs this season | C2, C3 | Transfer (D3a) |
| New players' details have arrived | C5 | Ask first, then D3a |

**The 150-point rule.** Compare each player with **every** higher board, not only the next one
up, and use Match Ratings. Since 2026 there is one exception: it doesn't apply to a player whose
opponents defaulted that board before the start (Rule C6). The LMS can't show when a board was
defaulted, so ask the captains.

**Tied players.** A player listed three times on boards 1 or 2, for any team, may not then play
for a lower team. A lower team is one with a higher number. Appearances on the top boards of the
4th team don't stop a player from playing for the 3rd. The `nca-tied-players` skill in this
repository makes the table for a club.

### Step 3: lock the result

Lock a checked result after the 3 days, so that it can't be changed. If captains disagree about
the score, leave it open and tell the League Secretary.

All games are rated, using the **actual** game result even when a penalty changes the match score
(Rule B16). So change the match score, never the result of a game that was played.

## Penalties

### What to apply

| Problem | Penalty |
|---|---|
| Defaulted match | 2 match points and a £20 fine (Rule D2a) |
| Breaking Rule B3, B4 or B15a | The same (Rule D2a) |
| Breaking Rule B2 (entries) | A £20 fine for the club (Rule D1) |
| Default win claimed without a full team list | Double default (Rule D2b) |
| Ineligible player or wrong board order (C2 to C7) | The player's game points plus half a point go to the opponents (Rule D3a) |
| Defaulting a board above the bottom one | The same transfer (Rule D3a) |

**Examples of Rule D3a**, in a four-board match:

| Riverside v Castle | Score on the boards | After the penalty |
|---|---|---|
| Riverside default board 2 | 1½ – 2½ | 1 – 3 |
| A Riverside player breaks Rule C6 and **loses** | 2 – 2 | 1½ – 2½ |
| A Riverside player breaks Rule C6 and **wins** | 2½ – 1½ | 1 – 3 |
| Riverside default board 2 and lose every other game | 0 – 4 | 0 – 4 (a score can't go below zero) |

### How to apply it

1. **Check the facts on the LMS**, including the comments on the match.
2. **Apply the penalty.** It follows from the rules, so it doesn't need a vote.
3. **Write to both captains** with the rule, the new score, and how to appeal (see the
   [template](#penalty-notice)).
4. For a defaulted match, **ask for the written explanation** that Rule B8 requires, if it
   hasn't come.
5. **Tell the Treasurer** about any fine, and the club secretary as well as the captain.
6. **Add it to your penalty log**: match, rule, date notified, fine, appeal, outcome. The 28 days
   for an appeal run from the date you notified the club (Rule D5).

If a penalty is appealed, leave it in place until the LMC decides, and add a comment saying so.
Then update the LMS to match the decision.

### Being fair

- **Be patient early in the season, but consistent.** A reminder is kinder than a penalty for a
  captain's first missing form. Give every club the same chance.
- **Don't decide your own club's cases alone.** Ask the League Secretary or the LMC chair to
  check any penalty that involves your club.
- **Say what you did and why.** In an LMC discussion, give the facts and the rule first, and your
  opinion separately.
- **Don't delete or edit captains' comments** without their agreement or an LMC decision.

### Rematches after a default

A defaulted match can only be replayed if the opponents are willing and the League Secretary
approves. Agree what happens to the penalty before anyone plays. If it goes ahead, clear the
players and result from the defaulted match and set the new date.

## Fixture changes

This is the most frequent request by email. Your part is small but important, because captains
rely on the date shown on the LMS.

1. **Look for the League Secretary's approval.** If you can't find it, forward the request and
   ask. Don't move the match on the captains' word alone.
2. Change the date, or mark the match as **Postponed** if there is no new date yet.
3. For a home and away swap, check that the LMS shows the new home team.
4. Reply to everyone in the conversation: "That's updated."
5. After a batch of changes, such as a club moving venue, ask the club to check its full list.

For a late team, add its fixtures only when the League Secretary confirms that the captains have
agreed them.

## Messages and the LMS

- **LMS comments don't send a notification, and they are public.** Ask captains to email you or
  the League Secretary instead, above all for disputes. Read the comments anyway when you check
  a result.
- **Agree cover with the League Secretary** before you tell captains that you will be away.
- **Keep your own copy of the results.** If the LMS loses data, you can tell captains exactly
  which matches to enter again. `scripts/lms.py` in this repository downloads a season.
- **Use `records@`** at the NCA domain, so that requests stay with the role when it changes hands.

### Personal data

These add to the [advice for every role](../general.md#personal-data).

- Collect only what Rule C5 needs. Dates of birth are for juniors only.
- Don't put dates of birth, home addresses or contact details in LMS comments, which are public.
- A concern about a child or vulnerable adult goes to the NCA Safeguarding Officers, not the LMC.
  See the [League Secretary guide](league-secretary.md#safeguarding).

## End of the season

- [ ] Chase the last results, and lock every match.
- [ ] Check that the penalties in your log match the LMS, and that no appeal is still open.
- [ ] Check the final order of tied teams (Rule B6): match points, game points, results between
      the teams, fewest defaulted boards, then a play-off.
- [ ] Confirm the final tables with the League Secretary.
- [ ] Write the AGM report: games played, players, estimates given, penalties by type, and any
      rule that caused trouble. Say how you counted, for example whether the Minor and Summer
      Leagues are included.
- [ ] Suggest rule changes. Proposals need a proposer and a seconder from different clubs.

### Handing over

Give your successor the role's mailbox, administrator access to the LMS, the list of estimates
and who agreed them, the penalty log, notes on Rule C5c decisions, the CSV import format, and an
updated copy of this guide.

## Templates

### Start-of-season message to captains

> Dear captains,
>
> The fixtures are now on the LMS. Please check your players' ratings before your first match:
>
> - The September ECF ratings are used all season.
> - A rating marked P counts as unrated. Please send me an estimate.
> - Last season's estimates have been cleared. Please send new ones.
> - For new players, I need the details in Rule C5 before or with their first result.
>
> Please enter results within 3 days, and verify the result when your opponents enter it.

### New player (for captains)

> **Club and team:** Riverside 2\
> **Name and ECF code:** Alex Example, 000000X\
> **Rating:** 1450 (full) *or* estimate 1400, because ...\
> **Date of birth:** (juniors only)\
> **Previous clubs or counties:** none\
> **After 1 January:** lives, works or studies in Nottinghamshire, or has played in the league before\
> **Consent:** the club holds the player's written consent (Rule C8)

### Missing result

> Hello both. I don't have a result for Riverside 2 v Castle 3 on 1 February. Please enter it on
> the LMS by [date]. If the match wasn't played or is in dispute, let me and the League Secretary
> know.

### Penalty notice

> Hello both. In Riverside 2 v Castle 3 on 1 February, Riverside defaulted board 2, which is above
> the bottom board. Under Rule D3a, half a point goes to Castle. The score is now 1 – 3.
>
> If the club wants to appeal, it should write to the League Secretary within 28 days and explain
> why this was not reasonably within its control (Rule D5).

### Defaulted match

> Hello. Riverside 2 did not field a team against Castle 3 on 1 February. Under Rule D2a, Riverside
> 2 loses 2 match points and the club is fined £20. Please send a written explanation to me or the
> League Secretary by [date] (Rule B8). The club may appeal to the League Secretary within 28 days
> (Rule D5).

## Points to settle with the LMC

The sources disagree, or don't say, on these points:

1. **Leniency.** Only the LMC can reduce a penalty (SO 2b). May the Records Secretary give captains
   time to put things right before applying one, for example early in the season? If so, how long?
2. **Agreeing to players under Rule C5c.** The rule gives no test. Would "the club is the nearest
   to the player's home or work" be enough, and should decisions be reported to the LMC?
3. **Partial ratings.** The Appendix says "Full only" but never says what a P-rating is, or that
   estimates are cleared each September. A sentence on each would prevent mistakes.
4. **Late results and missing explanations.** Rules B8 and B13 set duties, but no penalty.
5. **Several breaches in one match.** If two players break Rule C6, is the half-point transferred
   once or twice?
6. **Boards defaulted before the start (Rule C6).** How should captains report this, since the LMS
   has no place for it?
7. **Own-club cases.** The standing orders stop LMC members voting on their own club, but say
   nothing about applying penalties.
8. **Grading Results Officer.** SO 7 gives this officer the job of submitting games for rating, but
   the officers page lists nobody. Who makes sure that it happens?
9. **Fines.** Nothing says who tells the Treasurer about a fine, or who chases it.
