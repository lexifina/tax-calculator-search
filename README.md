# Tax calculator search

Official tax calculators (the ones tax authorities publish) are run on the same test cases as formal Lean models of the
tax law. Where the two differ, the difference is checked against the statute. A difference the statute does not support is
a calculator mistake.

Snapshot: 2 December 2026. Models: [lean-tax-models](https://github.com/lexifina/lean-tax-models).

## Headline results

Each figure is recomputed from this repository by `python check.py` and compared with `EXPECTED.json`.

| Figure | Value | What it counts |
|---|---|---|
| Calculator rows in the registry | 2,014 | every official calculator, table or worked example known; 1,624 distinct URLs, 155 country or territory codes |
| Rows with a ready adapter | 793 | a script can run the calculator on any test case; 759 distinct calculators after one-per-URL and duplicate removal |
| Test cases compared | 40,178 | cases where both calculator and model gave a figure (latest frozen-bundle sweeps, 756 adapters); 21,135 differ |
| Difference patterns | 2,418 | groups of cases where one calculator and the model differ the same way, from 496 adapters; leads, not mistakes |
| Open mistakes | 671 | distinct mistake records not withdrawn, in 336 calculators and 102 countries |
| Confirmed mistakes | 114 | in 97 calculators, 44 countries |
| Senior-audited, not confirmed | 49 | in 47 calculators, 32 countries |
| Second-checked, not confirmed | 93 | in 70 calculators, 31 countries |
| Found, no independent check yet | 415 | in 134 calculators, 53 countries; only 55 claim the calculator is wrong |
| Withdrawn / duplicates | 2,058 / 66 | not counted above |
| Calculator value under a working check | 74 % | share of value, current model builds (67 % on the frozen bundle; 94 % has a ready adapter) |

## What the numbers mean

- **Mistake**: one record: one distinct wrong result in one official calculator. A calculator can have several. The same
  mistake seen through two adapters of one calculator is counted once.
- **Rungs**: each open mistake is on exactly one of four rungs, which add up to the open total.
  - *Confirmed*: a reviewer other than the finder re-did the check with all five pieces of evidence (inputs, saved
    calculator response, statute quotation with URL and date, own arithmetic, tax year) and said confirmed; for re-checks
    since 28 November a script also found the quotation on the live official page.
  - *Senior-audited*: the five-point re-check was done but could not verify every point (for example no stated tax year).
  - *Second-checked*: an independent reviewer agrees the calculator is wrong; the five pieces are incomplete or unverified.
  - *Found*: one reviewer's verdict only. Of the 415 on this rung, 268 were put down to the model and 92
    were not settled, so only 55 are claims that the calculator is wrong.
- **Pattern**: a lead. 1,787 of 2,418 patterns were withdrawn (adapter or model wrong, or intended), 304 are model
  gaps, 211 are held unjudged, 71 unsettled, and 45 were judged calculator-wrong. A calculator-wrong pattern is
  not a confirmed mistake: those 45 now stand as second-checked 41, found 1, duplicate 2, withdrawn 1.
  All 114 confirmed mistakes come from earlier per-record reviews, not from the pattern pipeline.
- **Case**: one test household, company, purchase, supply or vehicle run through both calculator and model. A case
  differs when a compared tax line is off by more than 1 currency unit and 0.5 %.
- **Value**: GDP x reach of the tax (3 income tax, pay, social contributions; 1.5 VAT, property, vehicle, stamp; 1 other)
  x level (state 0.1, city 0.02), halved for each further calculator of the same country and tax (`tools/priority.py`).
  Shares are of the total over every distinct adaptable calculator. They are not shares of calculators or of tax revenue.
- **Working check**: an adapter whose sweep differs from the model in fewer than 80 % of compared cases and is not on the
  repair list.

## Layout

| Path | Contents |
|---|---|
| `registry/` | `registry.tsv` (every calculator), discovery lists (`discovered.tsv`, `discovery/`), `not_calculators.tsv`, `cannot_automate.tsv` (refused, login, manual), `refused.tsv`, `secondary_sources.tsv` |
| `adapters/` | one script per calculator: input mapping and parser |
| `tools/` | `sweep.py` (run calculator and model on a case grid), `cluster.py` (group differences into patterns), `replay.py` (offline re-run of the calculator side), `priority.py` (value method), `model.py`, `net.py`, `common.py` |
| `raw_cache/` | cached calculator responses, one archive per country (45,576 files), with `MANIFEST.tsv` |
| `data/diffs/`, `data/diffs_kept/` | per adapter: every test case with calculator figures, model figures and differences (frozen bundle; current kept builds) |
| `data/queue.tsv` | the difference patterns with their latest verdict |
| `data/` (other) | statute spot checks, official worked examples, repair-list ids, coverage files as published |
| `findings/` | `confirmed.jsonl`, `senior_audited.jsonl`, `second_checked.jsonl`, `found_unchecked.jsonl` (full records with evidence and statute quotation), `withdrawn.tsv` (id and reason), `duplicates_of_open.tsv`, `verdict_lines/` (the reviewer lines the records cite), `verifier.jsonl`, `EVIDENCE_MANIFEST.tsv` |
| `statutes/` | `INDEX.tsv` (country, title, official URL, fetch date, sha256) and `texts/` |
| `versions/` | model build per sweep (`sweep_builds.tsv`), bundle and current build hashes with lean-tax-models commits |
| `check.py`, `EXPECTED.json`, `REPRODUCE.md` | the reproduction check |

## Reproduce

`python check.py` (Python 3.9+, standard library only, a few seconds). Details and the full pipeline: `REPRODUCE.md`.

## Limits

- Live calculators change. Re-fetching can give different answers; the cached responses in `raw_cache/` are what the
  results rest on.
- The model side of a sweep needs the compiled Lean model builds listed in `versions/`; they are not in this repository.
- Verdicts were written by automated reviewers and are not re-derived by `check.py`; it checks counts, references and hashes.
- Reviewers' saved evidence files (about 2 GB) are listed with hashes in `findings/EVIDENCE_MANIFEST.tsv` but not included.
- 465 statute URLs are indexed; 385 have a held copy with a hash and 369 texts are included. Older reviews
  recorded their statute source inside the quotation only, so they have no index row.
- A few adapters read a statute or page copy from a local path outside this repository.
- Country counts use two-letter codes; UK and GB both occur.
