---
name: nca-data-setup
description: Set up or refresh data/ for the NCA League - LMS results, documents from the NCA website, the NCA officers and committee members, a table of every club's secretary, night and venue and every team's captain (from the latest handbook plus later changes found in email), and optionally an archive of the user's league emails. Use whenever data/ is missing or empty (as in a fresh clone), and when asked who captains a team, who a club's secretary is, or to refresh contacts, officers or website documents.
---

# Set up data/

`data/` is git-ignored, so a fresh clone has none of it. Work from the repository root. To
refresh only part of it, do "Before you start", that part's step, and the last step.

## Before you start

1. **Email.** Steps 5 to 7 read the user's email. If no email connector is available, ask the
   user to connect the account that gets their league email (in Claude, under connectors),
   or to save the latest handbook PDF into `data/` themselves. The search syntax and
   `download_gmail_attachment` below are for the Gmail connector; with another email
   connector, use its own search and download tools.
2. **LMS key.** If `secrets/lms-token` is missing, tell the user how to get one: log in to
   the [LMS](https://lms.englishchess.org.uk), open their user page (the number in its
   address is their user ID), create a key at
   `https://lms.englishchess.org.uk/lms/user/<user ID>/api-keys`, then run
   `mkdir -m 700 secrets` and save just the key, on one line, as `secrets/lms-token`. The
   key is read-only and shown only once. Never ask for it in chat. Without it, skip step 2.
3. **Worktrees.** If this checkout is a git worktree (`git rev-parse --git-dir` differs from
   `git rev-parse --git-common-dir`), the user's real `data/` and `secrets/` are in the main
   checkout. Ask the user before writing there. Give `lms.py` the main checkout's folders
   with `--data` and `--secrets`, and `contacts.py` and `officers.py` their output with
   `--out`.

## Steps

1. **Start the catalogue.** If `data/CATALOGUE.md` is missing, create it: a title, a line
   saying it indexes everything in `data/` and must be updated whenever a file is added,
   replaced or removed, and a table of files with their date, contents and source.
2. **LMS results:** `python3 scripts/lms.py`.
3. **NCA website.** Download into `data/nca/`, with a `.txt` copy beside every PDF and HTML
   file. The pages to use are listed under "NCA sources" in `CLAUDE.md`. Plain `curl` works;
   keep requests slow.
   - `league-rules/`: the current league rules PDF (linked from `/competitions/`), the
     `/league-rules/` page, and the notes for team captains.
   - `organisation/`: the constitution and standing orders (`/rules-regulations-minutes/`),
     the clubs page (`/clubs/`), and the officers page. Run `python3 scripts/officers.py` to
     write `officers.md`, as the officers page loads its tables separately.
   - `general-meetings/`, `lmc/`, `executive-committee/`: minutes and reports from
     `/meeting-minutes/`, from the last ten years. Minutes from before mid-2019 are on the
     old site. Name files by meeting date (`2026-07-07-agm-minutes.pdf`).
   - Find uploaded files with `/wp-json/wp/v2/media?search=...`.
4. **Email archive (optional).** Ask the user first: it is large and holds personal details.
   If they want it, ask how far back to go (for example, since they took on their role).
   Search for their league roles, committee addresses, fixtures, results and disputes. Save
   one text file per thread in `data/nca/emails/<season>/`, where a season runs July to June,
   named `<date>-<subject>-<first 8 characters of the thread ID>.txt`. Each file holds the
   subject, thread ID, a link to the thread, then each message's date, sender, recipients
   and body. Save useful attachments in `data/nca/emails/attachments/<season>/`, with a
   text copy, and list every thread in `data/nca/emails/INDEX.md`. Mark sensitive threads
   (safeguarding, health, disputes involving juniors) as such in the catalogue.
5. **The latest handbook.** It is sent by email, not put on the website. If the catalogue
   or the email archive already has one for the current season, check that no newer one
   has been sent since. Otherwise find the newest (Gmail: `handbook has:attachment`), and
   save the PDF in `data/nca/handbook/` as `<date sent>-handbook.pdf`, with its
   `pdftotext -layout` copy beside it.
6. **Club and team contacts.** Search email since the handbook's date for changes of
   captain or secretary, late entries and withdrawals (Gmail:
   `captain OR secretary OR "late entry" OR withdrawn after:<date>`), and read the threads.
   Write each change to `data/nca/organisation/contact-changes.tsv`, with the columns of
   `contacts.tsv`. Put the date and thread ID in `source`, and leave out details the email
   doesn't give. Then run:

   ```bash
   python3 scripts/contacts.py <handbook PDF> --teams data/nca/lms/<season>/fixtures.tsv
   ```

   It writes `contacts.tsv` and `clubs.tsv`. Fix any team it lists as "in the LMS but no
   captain" with another change row: look for the team's entry email, or ask the user.
7. **Update `data/CATALOGUE.md`** with every file written, its date and source, the
   handbook date, the contact changes applied, and anything noticed that the sources
   disagree on.

## What to tell the user

- What was set up, how old each source is, and anything still missing (such as a club
  secretary marked TBC, a key that isn't there, or a skipped email archive).
- Changes found in email that the handbook doesn't have yet. The League Secretary may want
  to send an updated handbook.
- `data/` holds personal contact details. Keep it local; never commit or publish it.
