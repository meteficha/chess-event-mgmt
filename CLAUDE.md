# CLAUDE.md

Guidance for Claude when working in this repository. Claude maintains this file
autonomously: update it in the same change whenever something durable is
learned or decided, and remove anything that is no longer true. Keep it short.

## Project

Automation workflows for chess events. The first target is the Nottinghamshire
Chess Association (NCA) League.

## Data

- Put all downloaded data, and anything derived from it, in `data/`. It is
  git-ignored and must never be committed. If it is missing or empty, run the
  `nca-data-setup` skill before anything else.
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

## Scripts

- `scripts/lms.py` downloads league fixtures, board results and tables as TSV; its
  docstring explains the output. Use it rather than calling the LMS APIs by hand,
  and rerun it when current data matters.
- `scripts/contacts.py` (captains, club secretaries, venues) and `scripts/officers.py`
  (NCA officers) make the other tables. Look people up there, or in the LMS, rather than
  guessing from an email.
- A git worktree has no `data/` or `secrets/`: they are in the main checkout. Ask before
  writing there, then pass `lms.py` `--data` and `--secrets`, and the others `--out`.
- Scripts are for agents: keep them simple, standard library only, with concise
  output. Add light tests and run `python3 -m unittest discover tests` after changes.
- GitHub runs the tests too (`.github/workflows/tests.yml`), without `data/` or
  `secrets/`, so tests must never need either.
- Credentials live in `secrets/` (git-ignored, listed in `README.md`). Never print,
  copy or commit them.

## Licences

- `roles/` is CC BY 4.0 (`roles/LICENSE`); everything else is MIT (`LICENSE`). Don't copy in
  code or text that these don't allow, such as GPL code or passages from NCA documents.

## Skills

- Skills live in `.claude/skills/<name>/SKILL.md`. Keep them short: put the logic in a
  tested script in `scripts/`, and list the skill in `README.md`.
- Recheck these whenever the league rules change: `nca-tied-players`
  (`scripts/tied_players.py`) implements rule C4; `nca-board-order`
  (`scripts/board_order.py`) implements rules B10, B11, C4, C6 and C7;
  `nca-results-check` (`scripts/results_check.py`) implements rules B8, B13, B15b, C2 to C7, D2a and D3a
  (`nca-weekly-report` reuses it);
  `nca-fixtures` (`scripts/fixtures.py`) implements rules B1 and B4.
- `scripts/fixtures_check.py` decides whether a fixture list is good. Keep it independent of
  `fixtures_solver.py`, with a deliberately broken list in the tests for every "must".

## Role guides

- `roles/nca/` holds NCA roles (`league-secretary.md`, `records-secretary.md`) and
  `roles/club/` holds club roles (`team-captain.md`). Advice shared by several roles goes in
  `roles/general.md`; link to it instead of repeating it. Keep NCA requirements (with rule or
  standing order references) separate from advice.
  Use role titles and made-up clubs; never real people or identifiable incidents.
- Recheck the guides' rule references whenever the league rules change.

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
  scripted requests to the web pages (403); don't try to bypass it. Use the JSON
  APIs instead, which plain `curl` can reach. Keep request rates low.
- LMS API v2 (preferred; read-only): base `/lms/lmsrest/v2`, spec at
  `/lms/lmsrest/v2/openapi.yaml`. Needs `Authorization: Bearer lmsk_...`; users
  create keys at `/lms/user/{uid}/api-keys`. Never commit a key. Has seasons,
  events, teams, fixtures and board results, but no league tables or postponements.
  The live server can lag behind the source, so trust the live spec.
- LMS API v1 (no key): POST JSON `{"org": 680, "name": "<event name>"}` to
  `/lms/lmsrest/league/{type}`, where type is `table`, `event` (fixtures), `match`
  (match cards), `club` (name = club code), `seasons` or `seasonsWithEvents`.
  Events are matched by exact name in active seasons; cells are display text.
- LMS source: branch `1.0.x-dev` (not the default `master`, which is the old
  Drupal 7 code) of https://git.drupalcode.org/sandbox/malcolmp-2152013.
