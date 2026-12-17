# Measurement: Google DeepMind "Formal Papers" metadata

**Measured by:** an agent session for Saluca Labs, 2026-12-16 (PT) / 2026-12-17 (UTC). Not yet
reviewed by a person. Every number below is reproducible from the scripts in `scripts/`.

## As-of times

| Snapshot | Meaning | Cutoff (UTC) | Works |
|---|---|---|---|
| PEAK | Largest state in the surviving git history | 2026-12-05 20:17:59 | 27,324 |
| C25051 | Same day, after removals (matches the video's "later count") | 2026-12-05 22:09:36 | 25,051 |
| POST-REWORD | After DeepMind's 2026-12-07 README change | 2026-12-07 23:59:59 | 25,024 |
| HEAD | As fetched; last upstream commit 2026-12-11 16:32:57 | fetched 2026-12-17 04:16:59 | 24,807 |

A "work" is one `formalization.yaml` in a period repository. The `formal-papers` repo itself is
PaperLib and holds no papers (its README says so).

## Method

1. **Repo list:** GitHub search API, `org:google-deepmind formal papers`: 43 repositories,
   `formal-papers` plus 42 period repos (`pre1500` ... `2026`), all created 2026-12-02.
2. **Fetch (`fetch_metadata.sh`):** for each period repo, `git clone --filter=blob:none
   --no-checkout --sparse`, then non-cone sparse checkout of `formalization.yaml`, `README.md` and
   `LICENSE` only. No Lean file was fetched, built or run. Hooks disabled. The commit each repo
   was measured at is in `results/repo_heads.txt`. The fetched files themselves are not
   redistributed here; rerun `scripts/fetch_metadata.sh` to get them from upstream.
3. **Timeline (`snapshot_counts.py`):** counted `formalization.yaml` paths in every commit's git
   tree (no file contents), then summed the latest commit of each repo at each moment. Output
   `results/timeline-total.csv`, `results/timeline-per-commit.csv`.
4. **Per-work fields (`measure.py`, run with `python -I`):** `yaml.safe_load` on each
   `formalization.yaml`, regexes on each README. Output `results/papers-<snapshot>.csv` and
   `results/summary-<snapshot>.json`. Past snapshots were produced by `measure_snapshots.sh`,
   which checks out each repo at its last commit before the cutoff and returns it to `main`.
5. **Subject:** the first entry of `classification.arxiv` (the work's arXiv category list),
   mapped to its archive (`math`, `cs`, `quant-ph`, ...). Works without that field are
   `unclassified` (4,897 at HEAD), never defaulted to a subject.
6. **Flag:** a README heading matching `Refuted Key Result(s)`. Broader counts also reported:
   any heading naming a refutation, a discrepancy or a counterexample.
7. **Megatheorem use:** any entry in `status.axioms` other than Lean's standard three
   (`propext`, `Classical.choice`, `Quot.sound`).

## Results

### Repositories
- 43 repos (1 PaperLib + 42 period). At PEAK and C25051, **19 period repos were empty**
  (`pre1500`, `1500s` ... `1990s`, `2000` ... `2003`). DeepMind's changelog: "2026-12-06:
  Populated all period repositories." At HEAD none is empty, but those 19 hold **31 works** in
  total; the oldest is Euclid, Elements IX.20 (`year: -300`). Works dated 2020 or later: 94.1%
  at PEAK, 93.8% at HEAD.

### Review, authors, method, model (HEAD; PEAK in brackets)
- `review.status`: `agent-reviewed` 24,806, `author-verified` 1 [27,324 of 27,324 `agent-reviewed`].
  The `author-verified` work is an outside contribution (formalization of an OpenAI manuscript,
  `other/unconditional-subexp-factoring`) whose verifier is the formalization's own author.
- `review.reviewers`: blank on 24,800; "dual-pass reviewer" 5, "dual-pass adversarial reviewer" 1,
  "automated-reviewer" 1. No reviewer names a system or person outside the pipeline.
- `author_endorsement`: `not-contacted` 24,793, `n/a` 14 [27,324 `not-contacted`]. Zero contacted.
- `automation.methods`: `autonomous` 24,798, `agent` 9.
- `models`: `Gemini 4` 24,194; blank 593; `Gemini` 20 [Gemini 4 26,686; blank 636; Gemini 2].
- `sorry_count` nonzero: 0.

### Licences of the source works (HEAD)
CC-BY-4.0 22,792 (91.9%); CC0-1.0 1,341; CC-BY-3.0 536; CC-PDDC 115; public domain 14;
CC-PDM-1.0 7; Apache-2.0 2. **CC BY, any version: 23,328 (94.0%).** 24,802 READMEs carry a
"Source & Attribution" section; 24,122 an "Adaptation Notice".

### Subjects (HEAD, arXiv primary archive)
math 12,701; unclassified 4,897; cs 4,378; other physics 709; quant-ph 620; stat 443; eess 424;
math-ph 417; q-bio 118; q-fin 55; econ 45.

### "Refuted Key Results" flags
| Snapshot | Works | Flagged | Share | math | cs |
|---|---|---|---|---|---|
| PEAK | 27,324 | 1,010 | 3.70% | 259 / 13,471 (1.92%) | 287 / 5,233 (5.48%) |
| C25051 | 25,051 | 897 | 3.58% | 239 / 12,612 (1.90%) | 241 / 4,618 (5.22%) |
| POST-REWORD | 25,024 | 0 | 0% | | |
| HEAD | 24,807 | 0 | 0% | | |

- Broader: any heading naming a discrepancy, counterexample or refutation: PEAK 3,027; C25051
  2,765; POST-REWORD 2,140; HEAD 2,132.
- The heading was removed on 2026-12-07, not the content. Example: `formal-papers-2021`
  `arxiv/2108.06497` lost its "Refuted Key Results" summary and gained the line "This
  formalization is of v2 of the paper on arXiv ... Any remarks here refer only to our attempt to
  formalize this specific version"; the counterexample declarations remain in its Formalization
  Notes. Of the 1,010 PEAK-flagged works, **805** are still present at HEAD; 716 of those READMEs
  still use a form of the word "refute".
- Removals: 2,273 works were removed between PEAK and C25051, 113 of them flagged (5.0%, against
  3.7% overall). Since PEAK, 3,114 works removed and 597 added. The repo does not say why.

### Versions (flagged works only, metadata only)
- PEAK flagged works by formalized arXiv version: v1 698, v2 101, v3+ 47, malformed 4, missing 160.
- Of the 805 flagged works still present, **246** had their `arxiv_version` field changed
  between PEAK and HEAD (DeepMind, 2026-12-07: "fixed some errors in arXiv version metadata").
- The metadata records the version formalized, **not** the latest version on arXiv. How many
  flags point at a paper the authors had already revised cannot be measured from these files.
  We did not query arXiv at scale.

### Megatheorems (unproved assumptions)
- Works whose axioms include a megatheorem: 27 at PEAK; **214 (0.86%)** at HEAD.
- 17 at HEAD assume the Riemann hypothesis (`PaperLib.RiemannZeta.re_eq_half_of_eq_zero`, 15)
  or GRH for Dirichlet L-functions (5; some use both counted once). The PaperLib source registers
  RH as a megatheorem pointing to Alpöge's external ~17M-line Lean proof, "too large to import
  directly" (https://github.com/google-deepmind/formal-papers/blob/main/PaperLib/NumberTheory/LSeries/RiemannHypothesis.lean).
- Most-used megatheorem at HEAD: a Matveev linear-forms-in-logarithms bound (26 works).

## Against the video ("Google Just Broke Math Again...", Tested In Public, 2026-12-12)

| Video | Ours | Verdict |
|---|---|---|
| 42 period repos, created Dec 2-4 | 42 period repos + PaperLib = 43; created 2026-12-02 | Matches; first content pushed 2026-12-05 |
| 27,939 papers on Dec 5 | Peak in surviving history 27,324 | Not reproduced |
| 27,286 name Gemini 4 | 26,686 at PEAK; 24,194 at HEAD | Not reproduced |
| Later Dec 5 count ~25,051, "more than 2,000 removed" | Exactly 25,051 at 22:09 UTC; 2,273 removed since PEAK | Matches |
| Every entry `agent-reviewed`; no authors contacted | True at every snapshot except one `author-verified` (added after PEAK) | Matches, with that exception |
| 19 of 42 repos (pre-1500 to 2003) empty | True on Dec 5; populated Dec 6; 31 works now | Was true; outdated |
| 94% published 2020 or later | 94.1% PEAK, 93.8% HEAD | Matches |
| ~13,744 math, ~5,386 CS, ~733 quantum | PEAK: 13,471 / 5,233 / 722 | Close; method differs |
| ~25,795 CC BY | HEAD 23,328 CC BY (PEAK 25,817 = 25,247 + 570) | Close at PEAK |
| 1,109 flagged (4%); math 2.1%, CS 5.9% | 1,010 (3.70%); 1.92% / 5.48% at PEAK | Not reproduced; same order |
| 219 of 920 flagged had newer arXiv version | Not measurable from metadata | Unverified |
| 237k Lean files; PaperLib 85,809; Mathlib ~8,754 | Not measured by design | Not checked |
| Flags "not a claim of error" (DeepMind) | README wording added/clarified 2026-12-07 | Matches, dated |

**Not done, deliberately:** building any Lean, reading Lean sources (except one PaperLib file
named above), querying arXiv for latest versions, or contacting anyone.

**Possible explanations for 27,939 / 1,109 (not tested):** a state that existed before a
force-push and is no longer in history; counting README files or directories rather than
`formalization.yaml`; or a different flag rule. Open question for whoever published those
counts.
