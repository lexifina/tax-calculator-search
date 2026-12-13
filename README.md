# Tax calculator search

Official tax calculators (the ones tax authorities publish) are run on the same test cases as formal Lean models of the
tax law. Where the two differ, the difference is checked against the statute. A difference the statute does not support is
a calculator mistake.

Snapshot: 3 December 2026. Models: [lean-tax-models](https://github.com/lexifina/lean-tax-models).

## Related repositories

Three repositories share one set of formal tax models and one source of law.

| Repository | What it holds | How it relates to this one |
|---|---|---|
| [lean-tax-models](https://github.com/lexifina/lean-tax-models) | Lean 4 models of 202 tax systems and their shared kernel | the model side of every comparison here; `versions/` names the model commit behind each sweep |
| **tax-calculator-search** (this repository) | official tax calculators run against those models, and the calculator mistakes found | |
| [tax-code-search](https://github.com/lexifina/tax-code-search) | drafting faults in the text of tax laws: dead references, contradictions, language versions that differ | the same statutes read for faults in the law itself rather than in the tools built on it |

The statutes all three read come from [Global law](https://github.com/lexifina/global-law), the world's law in git.

## Headline results

Each figure is recomputed from this repository by `python check.py` and compared with `EXPECTED.json`.

| Figure | Value | What it counts |
|---|---|---|
| Rows in the registry | 2,691 | every official page looked at: calculators, tables, worked examples, and pages that turned out not to be one; 2,169 distinct URLs, 155 country or territory codes |
| Rows with a ready adapter | 955 | a script can run the calculator on any test case; 913 distinct calculators after one-per-URL and duplicate removal |
| Test cases compared | 72,446 | cases where both calculator and model gave a figure (latest frozen-bundle sweeps, 875 adapters); 33,279 differ |
| Difference patterns | 2,455 | groups of cases where one calculator and the model differ the same way, from 507 adapters; leads, not mistakes |
| Open mistakes | 345 | distinct records that say the calculator is wrong and are not withdrawn, in 278 calculators and 84 countries |
| Confirmed mistakes | 296 | in 234 calculators, 76 countries |
| Senior-audited, not confirmed | 6 | in 6 calculators, 6 countries |
| Second-checked, not confirmed | 25 | in 24 calculators, 13 countries |
| Found, no independent check yet | 18 | in 17 calculators, 4 countries |
| Not counted as open | 269 + 1 | 269 differences a reviewer put down to the Lean model, 1 a reviewer could not settle |
| Withdrawn / duplicates | 2,387 / 72 | not counted above |
| Calculator value under a working check | 70 % | share of value, current model builds (70 % on the frozen bundle; 93 % has a ready adapter) |

The registry rows by status: ready 955, not a calculator 841, model does not price the tax 402, only an edition before 2026 is published 278,
adapter to write 135, not machine-readable 49, cannot be run by script 24, needs a login 7.

Open mistakes by family, kind and basis (the awesome-formal-law STANDARDS shape, from the site build of 2026-12-04): [findings/summary.json](findings/summary.json).

## What the numbers mean

- **Mistake**: one record: one distinct wrong result in one official calculator. A calculator can have several. The same
  mistake seen through two adapters of one calculator is counted once.
- **Open mistake**: a record whose latest verdict says the calculator is wrong. Each is on exactly one of four rungs, which
  add up to the open total.
  - *Confirmed*: a reviewer other than the finder re-did the check with all five pieces of evidence (inputs, saved
    calculator response, statute quotation with URL and date, own arithmetic, tax year) and said confirmed; for re-checks
    since 28 November a script also found the quotation on the live official page.
  - *Senior-audited*: the five-point re-check was done but could not verify every point (for example no stated tax year).
  - *Second-checked*: an independent reviewer agrees the calculator is wrong; the five pieces are incomplete or unverified.
  - *Found*: one reviewer's verdict only, and that verdict says the calculator is wrong.
- **Not counted as open**: a difference pattern with one reviewer's verdict that does not say the calculator is wrong.
  `findings/model_errors.jsonl` holds the 269 where the reviewer put the difference down to the Lean model;
  `findings/unsettled.jsonl` holds the 1 the reviewer could not settle. Neither is a calculator mistake as it stands.
  (The first snapshot counted both under "found", which made the open total 671.)
- **Pattern**: a lead. Of 2,455 patterns, 2,009 were withdrawn (adapter or model wrong, or the difference is intended),
  311 were put down to the model, 63 are unsettled, 52 were judged calculator-wrong, and 20 are not judged yet. A
  calculator-wrong pattern is not itself a mistake record: those 52 now stand as confirmed 44, second-checked 4, duplicate 2,
  withdrawn 2. Of the 296 confirmed mistakes, 108 come from the pattern pipeline and 188 from earlier per-record reviews.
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
| `registry/registry.tsv` | every row: id, country, tax, tax year, URL, kind, `adapter_status` |
| `registry/status_reasons.tsv` | why a row has its status (the note recorded when it was classified), and the not-a-calculator triage the value method uses |
| `registry/secondary_sources.tsv` | for calculators that are not machine-readable: the official table, published code or a copy of the official page used instead, or why none was found |
| `registry/discovered.tsv`, `registry/discovery/`, `registry/id_renames.tsv` | how the rows were found (hand lists, site crawl, web search), and id changes |
| `adapters/` | one script per calculator: input mapping and parser |
| `tools/` | `sweep.py` (run calculator and model on a case grid), `cluster.py` (group differences into patterns), `replay.py` (offline re-run of the calculator side), `priority.py` (value method), `model.py`, `net.py`, `common.py` |
| `raw_cache/` | cached calculator responses, one archive per country (45,576 files), with `MANIFEST.tsv`; `supplement_20261202.tar.gz` holds the 22 files cached after the first snapshot and `supplement_20261203.tar.gz` (in two parts) the 38,619 files cached after that |
| `data/diffs/`, `data/diffs_kept/` | per adapter: every test case with calculator figures, model figures and differences (frozen bundle; current kept builds) |
| `data/queue.tsv` | the difference patterns with their latest verdict |
| `data/replay_results.tsv`, `data/replay_by_country.tsv` | result of re-running the calculator side offline (see `REPRODUCE.md`, section B) |
| `data/` (other) | statute spot checks, official worked examples, repair-list ids, `world_estimate.json` (rough count of official calculators worldwide) |
| `findings/` | open mistakes by rung: `confirmed.jsonl`, `senior_audited.jsonl`, `second_checked.jsonl`, `found_unchecked.jsonl`; not open: `model_errors.jsonl`, `unsettled.jsonl`, `withdrawn.tsv` (id and reason), `duplicates_of_open.tsv`; `verdict_lines/` (the reviewer lines the records cite, with `LEGEND.md`), `verifier.jsonl`, `EVIDENCE_MANIFEST.tsv` |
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
- Offline replay of the calculator side reproduced every one of the 697 current-build sweeps it ran (35,748 cases) on the
  2 December snapshot; it has not been re-run on this one. It was not run for 62 adapters that drive a browser, and 59
  frozen-bundle sweep files pre-dated an edit to their adapter (`REPRODUCE.md`, section B).
- Reviewers' saved evidence files (about 2 GB) are listed with hashes in `findings/EVIDENCE_MANIFEST.tsv` but not included.
- 551 statute URLs are indexed; 392 have a held copy with a hash and 372 texts are included. Older reviews
  recorded their statute source inside the quotation only, so they have no index row. Where a note or adapter names
  a file with no URL, the copy is not in this repository and the official URL is the source.
- Country codes: the United Kingdom is `GB` in the registry's country column; it was first recorded under both `UK` and `GB`, so its calculators are ranked as one country in the value method. Ids keep the prefix they were given (`GB_` or `UK_`); counts treat both codes as one country.
- The 841 not-a-calculator rows stay in the registry so that a page is not looked at twice. The value method leaves out
  the 543 rows that were triaged when it was set; the others are still inside the value total.

## Licence

CC0 1.0 Universal (public domain dedication); see `LICENSE`.
