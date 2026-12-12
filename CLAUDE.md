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

## NCA sources

- Website: https://www.nottinghamshirechess.org (WordPress; plain `curl` works,
  and `/wp-json/wp/v2/media?search=...` finds uploaded files).
- League rules: current PDF is linked from `/competitions/`; the same text is at
  `/league-rules/`. Local copy: `data/nca/league-rules/` (2026-27 v2, downloaded
  2026-12-12). Rules are revised yearly and sometimes mid-season, so check for a
  newer version before relying on it.
- Results and tables: ECF League Management System,
  https://lms.englishchess.org.uk/lms/organisation/680. Cloudflare blocks
  scripted requests (403); don't try to bypass it.
