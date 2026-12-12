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
