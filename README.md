# Chess Event Management

Automation workflows for running chess events, starting with the
Nottinghamshire Chess Association (NCA) League.

## Guides

- [NCA League Secretary: what to do and how](roles/nca/league-secretary.md) (first draft)
- [Team captain: what to do and how](roles/club/team-captain.md) (first draft)

## Scripts

Python 3 standard library only; nothing to install.

- `scripts/lms.py` downloads a season's fixtures, results and tables from the LMS
  into `data/`. It needs an [LMS key](#secrets).

Run the tests with `python3 -m unittest discover tests`.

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
