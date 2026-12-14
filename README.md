# Chess Event Management

Automation workflows for running chess events, starting with the
Nottinghamshire Chess Association (NCA) League.

## Guides

- [Advice for every role](roles/general.md) (first draft)
- [NCA League Secretary: what to do and how](roles/nca/league-secretary.md) (first draft)
- [NCA Records Secretary: what to do and how](roles/nca/records-secretary.md) (first draft)
- [Team captain: what to do and how](roles/club/team-captain.md) (first draft)

## Skills

Open this repository in [Claude Code](https://claude.com/claude-code) and type the
skill's name, or just ask.

- `/nca-tied-players <club>` makes a table of which players may play for which of the
  club's teams under league rule C4. It needs an [LMS key](#secrets).
- `/nca-board-order <team> <available players>` suggests a line-up and board order for the
  team's next match, with up to three alternatives. It needs an [LMS key](#secrets).
- `/nca-fixtures <season>` builds the fixture list for a new season with the League Secretary:
  collects the clubs' requests, finds the ones that can't be met, solves, checks, and applies
  feedback with few changes. It takes about five minutes of computing per first draft.
- `/nca-results-check` checks the season's results for the Records Secretary: late results,
  penalties to apply with the corrected score, and new players. It needs an
  [LMS key](#secrets).
- `/nca-weekly-report` **emails** the same checks, with evidence and every club's tied-player
  table attached, to the addresses in `data/nca/report-recipients.txt` (one per line). Meant
  for a schedule. It needs an [LMS key](#secrets) and the Gmail connector.

## Scripts

Python 3 (3.11 or later) standard library only; nothing to install.

- `scripts/lms.py` downloads a season's fixtures, results and tables from the LMS
  into `data/`. It needs an [LMS key](#secrets).
- `scripts/tied_players.py` makes the rule C4 table for a club from those files.
- `scripts/results_check.py` finds late results and rule breaches in those files.
- `scripts/weekly_report.py` turns those checks into an email body and its attachments.
- `scripts/board_order.py` suggests board orders for a match from those files.
- `scripts/fixtures.py` builds, checks and reports a season's fixture list from a file that
  describes the clubs, divisions and requests (`fixtures_*.py` are its parts).

Run the tests with `python3 -m unittest discover tests`. GitHub also runs them on every
push to `main` and every pull request (`.github/workflows/tests.yml`).

## Data

Downloaded and analysed data lives in `data/`, which is git-ignored and must
not be committed. It won't exist in a fresh clone; create it with `mkdir data`.

## Secrets

Credentials live in `secrets/`, which is git-ignored and must not be committed.
It won't exist in a fresh clone; create it with `mkdir -m 700 secrets`.

| File | Contents |
|---|---|
| `secrets/lms-token` | API key for the ECF League Management System (LMS): just the key, starting `lmsk_`, on one line. |

To get an LMS key, log in to the [LMS](https://lms.englishchess.org.uk) and open
your user page. The number in its address is your user ID. Then create a key at
`https://lms.englishchess.org.uk/lms/user/<user ID>/api-keys`. It is shown only
once, and it is read-only: it cannot be used to change anything in the LMS.

## Licence and disclaimer

This is not an official publication of the Nottinghamshire Chess Association (NCA). The
guides are drafts and the scripts can be wrong: the current
[league rules](https://www.nottinghamshirechess.org/league-rules/) and the decisions of the
League Management Committee always take precedence.

- The guides in `roles/` are © 2026 Felipe Lessa, licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([full text](roles/LICENSE)).
- Everything else is under the [MIT License](LICENSE).

These licences don't cover the NCA's rules, handbook and other documents, or data from the
LMS, which belong to their owners.

If you adapt a guide, you can use this credit, with a link to the original:

> Adapted from "[title of the guide]" by Felipe Lessa, licensed under
> [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modified by [your name or club].

A short summary of your changes is welcome, but not required.
