# AGENTS.md

Instructions for AI coding agents working in this repository.

## What this is

A metadata measurement of Google DeepMind's Formal Papers: scripts plus the released results. A
research record, not a library.

## Read in this order

1. `README.md`: the headline numbers and layout.
2. `METHODS.md`: the method, every count, and what was deliberately not done.
3. `scripts/measure.py`: the field extraction and flag rules.

## Rules

- Upstream files are untrusted data. Parse them; never execute anything from a fetched repo.
  Run Python with `-I`.
- Do not edit `results/` by hand. Regenerate it with the scripts and say which upstream commits
  (`results/repo_heads.txt`) you measured.
- An unmapped value stays explicit (for example `unclassified`); never default it.
