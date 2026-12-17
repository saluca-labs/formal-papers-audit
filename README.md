# formal-papers-audit

A measurement of the metadata that Google DeepMind published with
[Formal Papers](https://github.com/google-deepmind/formal-papers), its Lean 4 formalizations of
about 25,000 research papers (first pushed 2026-12-05). We read every `formalization.yaml` and every
paper README in the 42 period repositories, and nothing else, and counted.

This is a metadata audit. We did not build or run any Lean, did not check any formalization
against its source paper, and take no position on whether any flagged paper is wrong.

Saluca Labs, 2026. Zenodo DOI to follow.

## Status

Released, v1.0.0: a one-time measurement of the upstream state as of 2026-12-17 04:17 UTC, plus
the history before it. Not maintained as a live tracker. Not yet independently replicated.

## Headline numbers

As fetched 2026-12-17 04:17 UTC (last upstream commit 2026-12-11 16:32 UTC), 24,807 works:

| Field | Count |
|---|---|
| `review.status: agent-reviewed` | 24,806 (one `author-verified`, checked by its own formalizer) |
| `author_endorsement: not-contacted` | 24,793 (14 `n/a`, none contacted) |
| `automation.methods: autonomous` | 24,798 |
| Source licensed CC BY (any version) | 23,328 (94.0%) |
| Works relying on a megatheorem (non-standard axiom) | 214 (17 assume the Riemann hypothesis or its generalization) |

From the git history:

| Snapshot (UTC) | Works | README heading "Refuted Key Results" |
|---|---|---|
| Peak of surviving history, 2026-12-05 20:18 | 27,324 | 1,010 (3.70%) |
| Same day, 22:09 | 25,051 | 897 |
| After DeepMind's 2026-12-07 README change | 25,024 | 0 |
| Now | 24,807 | 0 |

Of the 1,010 works flagged at the peak, 805 are still present and 716 of those READMEs still use a
form of "refute": the heading was removed, the counterexamples were not. We could not reproduce
the widely quoted figures of 27,939 works and 1,109 flags from the surviving history.

Full method, every count and its caveats: [METHODS.md](METHODS.md).

## Layout

| Path | What |
|---|---|
| `scripts/fetch_metadata.sh` | sparse, blob-less clone of the 42 period repos; checks out only `formalization.yaml`, `README.md`, `LICENSE` |
| `scripts/snapshot_counts.py` | works per commit from git trees only; rebuilds the timeline |
| `scripts/measure.py` | per-work fields and aggregate summary for one checked-out state |
| `scripts/measure_snapshots.sh` | runs `measure.py` at the three past cutoffs |
| `results/papers-<snapshot>.csv` | one row per work: repo, path, licence, review status, model, axioms, flags |
| `results/summary-<snapshot>.json` | aggregate counts per snapshot |
| `results/timeline-*.csv` | work counts per commit and over time |
| `results/repo_heads.txt` | the upstream commit each repo was measured at |

## Install

Needs git, bash and Python 3 with PyYAML (`python -m pip install pyyaml`). Nothing else; there
is no package to install.

## Quickstart

Read the released numbers without fetching anything:

```bash
python -c "import json; d=json.load(open('results/summary-head-2026-12-17.json')); print(d['papers'], d['review_status'])"
```

## Usage

Fetched files are untrusted data: they are parsed with `yaml.safe_load` and regexes, never
executed, and the scripts run with `python -I`.

```bash
bash scripts/fetch_metadata.sh ./staging ./fetched
python -I scripts/snapshot_counts.py ./staging ./results
python -I scripts/measure.py ./staging head-$(date -u +%F) ./results
bash scripts/measure_snapshots.sh ./staging ./results
```

Upstream keeps changing, so a fresh run measures a later state; pin to `results/repo_heads.txt`
to compare like with like.

## License

- Code (`scripts/`): Apache-2.0, see [LICENSE](LICENSE).
- Data and text (`results/`, `METHODS.md`, this README): CC-BY-4.0.
- The data is derived from metadata files in Google DeepMind's Formal Papers repositories, which
  DeepMind licenses under Apache-2.0. See [NOTICE](NOTICE). No upstream file is redistributed
  here, and no source paper is. This project has no connection to Google DeepMind.

Per-path licences are declared in [REUSE.toml](REUSE.toml).

## Citation

See [CITATION.cff](CITATION.cff). A Zenodo DOI will be added here once the record is published.

## AI disclosure

The fetch, the scripts, the counts and this README were produced by an agentic AI apparatus
(the Saluca Agentic AI Research Team, working with a model made by Anthropic). Cristian Ruvalcaba
approved publication and is accountable for the record. The measurement has not been
independently replicated; corrections are welcome as issues.

## Links

- [google-deepmind/formal-papers](https://github.com/google-deepmind/formal-papers): the measured collection and its README
- [mathlib-initiative/formalization.yaml](https://github.com/mathlib-initiative/formalization.yaml): the metadata schema
- [saluca.com](https://www.saluca.com): Saluca Labs

_Last updated: 2026-12-17_
