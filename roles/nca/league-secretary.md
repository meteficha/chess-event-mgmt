# NCA League Secretary: what to do and how

This guide is for whoever holds the League
Secretary role in the Nottinghamshire Chess Association (NCA) League, and for
anyone covering it.

It combines two things, and tries to keep them apart:

- **What the NCA requires.** These points carry a reference: "Rule B15" is a
  [league rule](https://www.nottinghamshirechess.org/league-rules/) (2026-27
  edition), and "SO 5b" is a section of the League Management Committee (LMC)
  [standing orders](https://www.nottinghamshirechess.org/rules-regulations-minutes/).
- **What has worked in practice.** Everything without a reference is advice from
  running the league, not a requirement.

Rules can change every year, so check the current edition before relying on a
rule number here. Open questions are listed [at the end](#points-to-settle-with-the-lmc).
Club names in the examples are made up.

Read this with the [advice for every role](../general.md).

## The role in brief

The League Secretary and Records Secretary share the day-to-day running of the
league, under the LMC (Rule A1). The League Secretary looks after **entries,
fixtures and disputes**. The [Records Secretary](records-secretary.md) looks after **results, players and
penalties**.

| Job | Who does it |
|---|---|
| Send out and collect entry forms | League Secretary (SO 5c, Rule B2) |
| Decide the divisions | LMC (SO 1a) |
| Compile the fixture list and handbook | LMC is responsible (SO 1b, 1c); the League Secretary usually does the work |
| Approve fixture changes | League Secretary (SO 5d, Rule B15) |
| Admit late teams to the bottom division | League Secretary (SO 5a) |
| Receive disputes and appeals, gather the facts, call LMC meetings | League Secretary (SO 5b, Rules B13, D5) |
| Decide disputes; reduce or cancel penalties | LMC only (SO 2a, 2b) |
| Check and publish results, apply penalties and notify teams | Records Secretary (SO 6a) |
| New players, rating estimates and eligibility | Records Secretary (Rule C5 and the rules appendix) |
| Update fixtures and logins on the ECF League Management System (LMS) | Records Secretary, in practice |
| Collect entry fees and fines | Treasurer, in practice |
| Call the AGM and Rules Revision Meeting | General Secretary |
| Safeguarding concerns | Safeguarding Officers |
| Book the venue, get in on match nights, have the equipment ready | Home club (Rule B7); the League Secretary doesn't deal with venues |
| Keep the league told of its current contacts, especially when officers change | Each club (Rule B3) |

The League Secretary is elected at the AGM and is automatically an LMC member.

## The year at a glance

| When | What to do | Fixed deadline |
|---|---|---|
| April – May | Suggest rule changes; attend the Rules Revision Meeting | Meeting held by 10 June |
| May | Send entry forms to every club | 31 May (SO 5c) |
| June | Chase entries; write a short report for the AGM | Entries due 30 June (Rule B2) |
| July | AGM; LMC sets the divisions; put all club requirements in one sheet | |
| Late July – mid August | Build the fixture list; send drafts for comment | |
| Late August | Publish the final fixtures and handbook; send the fixtures to the Records Secretary for the LMS | Handbook out 14 days before the season starts (SO 1c) |
| September | Corrections to contact details; season starts | Season opens 1 September (Rule B1) |
| October | Ask clubs to check their December and January room bookings | |
| November | Last month for clubs to request extra teams | 30 November (Rule B2) |
| January | Check that matches between teams of the same club are done | 31 January (Rule B4) |
| February – April | Chase matches that still have no date | |
| May | Make sure every match is played | 15 May (Rule B1) |

Fixture changes and disputes can arrive at any time from September to May. Expect
fixture changes to be the most frequent job by far.

## Before the season

### 1. Collect the entries

1. Update last year's entry form and send it to every club secretary by 31 May.
   Copy in team captains so that the request isn't missed.
2. Ask for an early indication of team numbers by mid-June. The LMC needs time to
   think about divisions.
3. Chase clubs that haven't replied. Say clearly that silence does not mean "same
   as last year".
4. Ask every club to use the same form. Replies in different formats are slow to
   combine and easy to misread.
5. Put everything into one sheet, then send each club its own line to check.

The form needs to capture:

- club secretary, treasurer, and a captain with phone and email for each team
- home night, venue and start time (7.15, 7.30 or 7.45 pm, Rule B7)
- the **maximum number of home matches** the venue can hold on one night
- whether the venue is **shared with another club**, and the combined limit
- earliest dates for home and away matches
- exact dates to avoid, and which teams they apply to ("school holidays" is not
  enough)
- teams that should not play on the same night, such as those that share players
- access for disabled players, and how much notice the club needs
- preferred division, with reasons, if the club wants something unusual

After 30 June, only a club's secretary can propose new teams (Rule B2). The Minor
League has its own coordinator and its own entries.

### 2. Get the divisions decided

The LMC decides this, not the League Secretary. Your part is to prepare the
meeting and leave with a clear answer.

1. Before the meeting, circulate last season's final tables, the list of entries,
   and two or three workable structures.
2. Show what each structure means: who goes up or down unexpectedly, how many
   matches each team gets, and whether the fixtures fit before 15 May.
3. If the structure is unusual, give clubs about a week to comment.
4. Ask for the final list in writing, with one clear table of teams by division.
   **Build the fixtures from that table only**, because earlier versions stay in
   circulation.

Number of matches to schedule in a division:

| Teams | Playing everyone twice | Playing everyone once |
|---|---|---|
| 8 | 56 | 28 |
| 9 | 72 | 36 |
| 10 | 90 | 45 |
| 14 | 182 | 91 |

Things the LMC usually weighs up:

- Two teams up and two down is the normal pattern, but it is not in the rules.
- An extra team in a high division can mean extra relegations when it shrinks back.
- Leave room in the bottom division for late entries.

### 3. Build the fixture list

The `/nca-fixtures` skill in this repository does most of this section with you: it checks the
requests, builds a list in about five minutes, checks it, and applies feedback while keeping
the other dates. You still make the decisions.

**Agree the priorities first.** No list satisfies every wish. Ask the LMC to rank
the preferences below before you start, so that you aren't asked to swap one for
another after each draft.

Must be met:

- every pair in a division meets the right number of times
- each match is on the home club's night, inside the season
- venue limits are respected, including shared venues
- no team plays twice on one night
- teams from the same club in the same division play each other first, and finish
  those matches by 31 January (Rule B4)
- no team plays on consecutive nights
- clubs' dates to avoid, Christmas and bank holidays

Preferences to rank, in the order the skill uses unless the LMC prefers another:

1. what clubs asked for "if possible"
2. no three away matches in a row
3. an even spread: no more than three weeks in a row with a match, and no long gaps
4. a club's neighbouring teams on different nights
5. a similar number of matches before and after Christmas
6. no three home matches in a row
7. the last two weeks of the season kept free for postponed matches

**Look for requests that can't all be met** before you build anything. Count them: if one club
may only play at home when another club does, it can't have more home matches than the other.

**Draft, review, finalise:**

1. Check the list yourself before anyone else sees it:
   - [ ] teams and divisions match the LMC's final table
   - [ ] the number of matches is right in every division
   - [ ] every "must" above holds
   - [ ] the totals by team, by date and by venue agree with each other
2. Ask one or two experienced people to look at it.
3. Send the draft to all club secretaries with a deadline, normally about a week.
   Include views by division, by team, by club and by date, plus a spreadsheet.
4. Collect the comments, then **change individual matches rather than starting
   again**. A fresh list makes every club repeat its checks.
5. For each change, check both teams, both clubs' other matches that night, and the
   venue limit. Get the other club's agreement.
6. With each new version, send a short table of what changed (see
   [templates](#fixture-changes-since-the-last-version)). Number the versions.
7. Set a final date. After that, the normal rearrangement process applies.

If you use a computer program or an AI tool, run the same checks on its output every
time. Such tools can quietly break a constraint that an earlier version respected.

**For the LMS**, send the Records Secretary a CSV file with these four columns. The
team names must match the LMS exactly.

```csv
Event Name,Home Team,Away Team,Date
Division 1,Riverside 1,Castle 1,2026-09-14
```

### 4. Publish the handbook

Send it to all club secretaries and team captains, and copy in the LMC and
Executive Committee. It contains:

- notes for team captains
- league rules, with this year's changes highlighted
- club details and contacts
- the final fixture list
- match scorecards

Before sending:

- [ ] Read last year's captains' notes line by line. Names, season dates, fees and
      contact addresses go out of date.
- [ ] Copy the rules from the published version, not from last year's handbook.
- [ ] Explain what counts as **interference in a game**. The May 2026 Rules Revision
      Meeting asked the League Secretary to do this before the season.
- [ ] Include basic guidance for new captains: exchanging team lists, checking the
      clocks, entering results, keeping scorecards, and how to postpone a match.
- [ ] Ask captains to check their own details and tell you about mistakes.
- [ ] Use PDF for the version captains will read.

After sending, watch for bounced emails and fix those addresses. Send the files to
the webmaster too, leaving personal contact details out of anything published on
the website. Some clubs, especially student clubs, only confirm their captains once
the season is close, so plan to send one corrected contact list in September.

## During the season

### Fixture changes

**The rules.** A captain who wants to move a match must tell the opposing captain,
ask the League Secretary for permission, and give a compelling reason (Rule B15a).
The captains must agree a new date within 14 days of the original date and tell the
League Secretary (Rule B15b). If they can't agree in time, the League Secretary may
choose the date and, if needed, the venue (SO 5d). Swapping home and away counts as a
change too.

**How strict to be.** The rules don't define a "compelling reason", so it is your
judgement. Be lenient when both captains are happy to move the match: a game played
later is better than a default. Being short of players is then a good enough reason,
even at short notice.

Be stricter when the opposing captain objects, when the same team keeps asking, or when
a late-season move could affect promotion or relegation. Being lenient about the reason
doesn't remove the other steps: the captains still need your permission, and must still
agree a new date within 14 days of the original one.

**What to do:**

1. Check that the request has the match, the current date, the proposed date, the
   reason, and the **agreement of both captains**. If something is missing, ask for it
   straight away.
2. Check the new date against the
   [checklist for every role](../general.md#choosing-a-new-date-for-a-match). Check too that it
   doesn't give anyone an unfair advantage late in the season.
3. Reply to both captains and the Records Secretary. Say "approved", and ask the
   Records Secretary to update the LMS.
4. Check that the LMS was updated.

**If there is no new date yet**, you can approve the postponement, ask for the match to
be marked as postponed, and note the day the 14 days run out. Offer two to four dates that
work when you approve the postponement. If the 14 days run out, ask the captains how they
are getting on and whether you can help. Some matches just need a little longer. Choosing
the date yourself (SO 5d) is a last resort.

**If the match is only days away**, don't wait for every detail. Send both captains one
message that approves the postponement *if the opposing captain agrees*, and gives the
deadline for a new date. Say who needs to reply, and that the match goes ahead as planned
until they agree. There is a [template](#postponement-if-the-opposing-captain-agrees) below.

Most requests come from **venues being unavailable**: private parties, staff events,
building work, or a club losing its premises. Player shortages and transport problems
come next. Asking clubs in October to confirm their winter bookings brings many of these
forward, while there are still free dates.

**Keep a list of open requests.** A request is easy to miss when it arrives as a reply
to an old email, through the LMS contact form, or in a busy week. A simple table of
match, date asked, status and 14-day deadline is enough.

### When a club changes venue

1. Ask the club for one list of every affected match, with a proposed date for each.
2. Give approval in principle quickly, so the club can contact its opponents.
3. Approve each match once the opposing captain agrees.
4. Send one final list to all affected captains and the Records Secretary.
5. Have the handbook, the LMS and the website updated. Ask the club about access, parking
   and the number of matches the new venue can hold.

### Late entries

1. The request must come from the club's secretary, by 30 November (Rule B2). Late teams
   go in the bottom division (SO 5a).
2. Ask for the captain's name and contact details, home dates and any restrictions.
3. Reply within a few days with a decision and a date for the fixtures. Players are
   waiting, and every week lost makes the fixtures harder to fit in.
4. If the club already has a team in that division, the two should meet first (Rule B4).
   If that is no longer possible, ask the LMC before agreeing to anything else.
5. Draft the fixtures. Check both teams' other matches, venue limits, and the balance of
   home and away matches.
6. Send them to every captain in the division with a reply deadline.
7. Confirm the final list to the division and the Records Secretary, **at least two
   weeks before the first match**.

### Withdrawals

- If a team completed **less than half** of its fixtures, its results are removed from the
  table. If it completed half or more, its remaining matches count as defaults (Rule B5).
- Tell the LMC, the Records Secretary and every captain in the division.
- Clubs left with gaps may ask to move matches. Treat those as normal fixture changes.

### Defaulted matches

1. A team that fields fewer than half its players defaults the match, and must send a
   written explanation to the League or Records Secretary (Rule B8). Ask for it if it
   doesn't arrive.
2. The Records Secretary applies the penalty: two match points and a £20 fine (Rule D2a).
3. A rematch is only realistic if the other team is willing, and you approve it. The
   opponents are free to say no. Agree with the Records Secretary what happens to the
   penalty, and take it to the LMC if it needs to be cancelled.

### Changes of captain or contact details

A team must tell you, and every captain in its division, about a new venue, captain or
contact details (Rule B3). When you hear of a change:

1. Check that the division's captains know, and tell them if not.
2. Update your contact list, and ask the Records Secretary about LMS access.
3. Ask captains to update their own email address on the LMS. The Records Secretary can't
   do that for them.

### Disputes and appeals

There are two routes, with different deadlines:

| | Dispute about a match | Appeal against a penalty |
|---|---|---|
| Who raises it | A team captain | The club |
| Deadline | 3 days after the match (Rule B13) | 28 days after being notified (Rule D5) |
| What they must show | What happened and what they want | Why the problem was not reasonably within the club's control |
| Who decides | LMC | LMC |

**You gather the facts and the LMC decides.** The standing orders do not let the League
Secretary reduce or cancel a penalty, even when the case looks obvious. You can explain a
rule, help both sides to settle, or point out that an appeal looks weak. If the club still
wants a decision, pass it on.

1. **Acknowledge it** within a day or two. Explain the process and the likely timing.
2. **Check that it comes by the right route.** It should be an email from the captain or
   club, not an LMS comment or a social media post.
3. **Check your own position.** If your club is involved, or could gain from the outcome,
   hand the case to the LMC chair and stay out of it.
4. **Gather the evidence** while memories are fresh:
   - [ ] a written account from each captain, including what they are asking for
   - [ ] accounts from the players involved, and any witnesses
   - [ ] photos of both signed scorecards
   - [ ] the result on the LMS, and any penalty already applied
   - [ ] the rules or Laws of Chess that apply
5. **Let each side see and answer** the other's account.
6. **Write one short paper** for the LMC: what is being asked, the agreed facts, the facts
   in dispute, the relevant rules, the options, and any date by which a decision is needed.
7. **Send it only to members who can vote.** The shared LMC address reaches everyone,
   including members from the clubs involved. Send attachments as PDFs or images, because
   the mail system may reject attached emails.
8. **Arrange the decision**, by email or online meeting. At least five members must vote,
   and nobody votes on a matter that directly concerns their own club (SO 4c, 4d). If fewer
   than five members can vote, the others may jointly agree to let an excluded member vote.
9. **Make sure the outcome is sent** to both clubs and the Records Secretary, with reasons.
   The LMC must publish its decisions and the minutes of its meetings (SO 2a, 4e).

Keep a log of each case with the date raised, the clubs, the rule, the status and the
decision. It helps the LMC to stay consistent, and it shows which rules need changing.

Two points to remind captains about each season:

- Most problems are best settled on the night, by the two captains.
- Keep the signed scorecards until the season ends.

### Safeguarding

If a concern involves a child or a vulnerable adult, **don't investigate it yourself and
don't handle it as a league dispute**.

1. If someone is in immediate danger, call 999.
2. Otherwise, pass it to the NCA Safeguarding Officers within 24 hours. Their details and
   the policy are on the [NCA website](https://www.nottinghamshirechess.org).
3. Keep the details to the people who need them. Don't copy in the whole LMC.
4. Ask the Safeguarding Officers before the LMC looks at any related question, such as the
   match result.

## End of the season

- [ ] In April, list every match without a result or a date, and chase it.
- [ ] Confirm the final tables with the Records Secretary, including any decision still open.
- [ ] Tell the General Secretary and Treasurer who won each division, for trophies and
      prizes.
- [ ] Note which rules caused trouble. Changes can only be made at the Rules Revision
      Meeting, and proposals need a proposer and a seconder from different clubs. The
      General Secretary sets the deadline, usually in late April.
- [ ] Write the League Secretary's report for the AGM, due in late June.
- [ ] Tell the General Secretary early whether you want to continue.

## Working habits that help

These add to the [advice for every role](../general.md).

- **Use `leaguesecretary@`** at the NCA domain, not just your own address.
- **Set aside time in August.** The fixtures, the handbook and the corrections all land in
  the same few weeks.
- **Arrange cover before you need it.** If you will be busy or away, name a person and tell
  the LMC, the Records Secretary and the captains exactly what they can decide.
- **Don't approve your own team's requests.** Ask the LMC chair to do it. For another team in
  your own club, approve a change only if the opposing captain agrees, and copy in the Records
  Secretary. If there is any disagreement, ask the LMC chair to decide.

### Handing over

Give your successor the role's mailbox, the current contact list, the entry form and entries
sheet, the fixture list in an editable format, the handbook source files, the list of open
fixture changes, the disputes log, and an updated copy of this guide.

## Templates

### Fixture change request (for captains)

> **Division:** 4\
> **Match:** Riverside 2 v Castle 3\
> **Current date:** Monday 1 February 2027\
> **Proposed date:** Monday 8 February 2027\
> **Reason:** Our room is not available on the current date.\
> **Agreed by:** both captains (see the messages below)

### Approval

> Thank you both. I approve moving Riverside 2 v Castle 3 from 1 February to 8 February 2027.
> [Records Secretary], could you please update the LMS?

### Postponement with no new date

> I approve postponing Riverside 2 v Castle 3. Under Rule B15, please agree a new date and
> let me know by 15 February 2027. [Dates] could work, if the venue is free.

### Postponement if the opposing captain agrees

> Riverside 2 have asked to postpone Riverside 2 v Castle 3 on 1 February 2027, because
> [reason]. I approve this if Castle 3 agree. [Castle 3 captain], please reply to us both as
> soon as you can. Until then, the match goes ahead as planned.
>
> If you agree, please settle on a new date and let me know by 15 February 2027 (Rule B15b).
> [Dates] could work, if the venue is free.

### Fixture changes since the last version

| Division | Home | Away | Old date | New date |
|---|---|---|---|---|
| 4 | Riverside 2 | Castle 3 | 1 Feb 2027 | 8 Feb 2027 |

### Reply to a dispute or appeal

> Thank you for your email. I have received your [dispute / appeal] about [match].
> Please send me by [date]: your account of what happened, the result you are asking for and
> why, and photos of the signed scorecards. I will ask the other club for its account too.
> The LMC makes the decision, and I will let you know when to expect it.

## Points to settle with the LMC

The sources disagree, or don't say, on these points:

1. **Deadline for late teams.** Rule B2 says clubs may ask until 30 November. SO 5a lets the
   League Secretary admit teams until 31 December. This guide uses 30 November.
2. **Handbook deadline.** SO 1c says 14 days before the start of the season. The season opens
   on 1 September, but matches usually begin a week or two later. Which date counts?
3. **First decisions on disputes.** The standing orders send every decision to the LMC. Should
   the League Secretary be able to make a first decision, with the LMC hearing appeals?
4. **Relaxing Rule B4.** Nothing says who may allow same-club matches to be played later when
   a team enters late.
5. **LMC membership.** The published standing orders still say nine members. The May 2026
   Rules Revision Meeting changed this to one member per club.
6. **Fixtures as a separate job.** The Executive Committee has discussed separating the
   fixture list from the in-season work. If that happens, this guide should be split too.
