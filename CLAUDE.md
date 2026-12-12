# CLAUDE.md

Guidance for Claude when working in this repository. Claude maintains this file
autonomously: update it in the same change whenever something durable is
learned or decided, and remove anything that is no longer true. Keep it short.

## Project

Automation workflows for chess events. The first target is the Nottinghamshire
Chess Association (NCA) League.

## Data

- Put all downloaded data, and anything derived from it, in `data/`. It is
  git-ignored and must never be committed.
- This repo is pushed to GitHub. Don't copy contents of `data/` (e.g. player
  names or contact details) into code, docs, test fixtures or commit messages.
  Use made-up examples instead.
- `data/CATALOGUE.md` is the index and the place for notes about the data. Read it
  before looking for or downloading data, and
  update it in the same step whenever a file is added, replaced or removed.
- Keep a `.txt` copy beside each PDF or HTML file (`pdftotext -layout`) so the
  data can be searched with `grep`.
- Never reference specific data from `data/` in this file: no individual files,
  versions, download dates, findings or summaries. Put those in the catalogue.

## NCA sources

- Website: https://www.nottinghamshirechess.org (WordPress; plain `curl` works,
  and `/wp-json/wp/v2/media?search=...` finds uploaded files).
- League rules: current PDF is linked from `/competitions/`; the same text is at
  `/league-rules/`. Check there for a newer version before relying on a local copy.
- Minutes: indexed at `/meeting-minutes/`. Those before mid-2019 are on
  http://oldsite.nottinghamshirechess.org. Constitution and standing orders are at
  `/rules-regulations-minutes/`.
- Tables on `/officers/` load separately; the request URLs are in the page source
  (`data_request_url`).
- Results and tables: ECF League Management System,
  https://lms.englishchess.org.uk/lms/organisation/680. Cloudflare blocks
  scripted requests (403); don't try to bypass it.
