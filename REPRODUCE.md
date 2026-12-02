# Reproduce

Everything below runs from the repository root. Figures are those of the 2 December 2026 snapshot.

## A. Headline figures from the committed data (offline, seconds)

```
python check.py
```

Python 3.9 or later, standard library only (snapshot made with Python 3.12.3). It recomputes each figure and compares it
with `EXPECTED.json`; exit code 0 and `OK` mean every figure matches.

| Step | Figure | Expected | Computed from |
|---|---|---|---|
| 1 | registry rows / distinct URLs / country codes | 2,014 / 1,624 / 155 | `registry/registry.tsv` |
| 2 | rows with a ready adapter / still to write | 793 / 49 | `registry/registry.tsv`, column `adapter_status` |
| 3 | test cases compared / differing | 40,178 / 21,135 | `data/diffs/*.jsonl` of ready adapters, one per URL |
| 4 | adapters matching the model in every case | 283 of 756 | same |
| 5 | difference patterns / adapters with one | 2,418 / 496 | `data/queue.tsv` |
| 6 | patterns judged / held | 2,207 / 211 | `data/queue.tsv`, column `status` |
| 7 | patterns judged calculator-wrong | 45 in 21 calculators | `data/queue.tsv` |
| 8 | open mistakes / calculators / countries | 671 / 336 / 102 | `findings/*.jsonl` |
| 9 | confirmed mistakes / calculators / countries | 114 / 97 / 44 | `findings/confirmed.jsonl` (a record merged into another is left out) |
| 10 | senior-audited / second-checked / found | 49 / 93 / 415 | `findings/senior_audited.jsonl`, `second_checked.jsonl`, `found_unchecked.jsonl` |
| 11 | found, by kind: calculator wrong / model error / not settled | 55 / 268 / 92 | `findings/found_unchecked.jsonl`, field `source_status` |
| 12 | withdrawn / duplicates / all records | 2,058 / 66 / 2,797 | `findings/withdrawn.tsv`, `duplicates_of_open.tsv` |
| 13 | share of value with a ready adapter | 0.939 | `registry/`, `tools/priority.py` |
| 14 | value under a working check: frozen bundle / kept builds | 0.668 / 0.74 | `data/diffs`, `data/diffs_kept`, `data/adapters_on_repair_list.tsv` |
| 15 | verifier: re-check lines passed / distinct mistakes passed | 149 of 169 / 119 of 126 | `findings/verifier.jsonl` |
| 16 | statute spot checks: calculators / agree / wrong / adapter wrong / unclear | 243 / 151 / 20 / 5 / 67 | `data/statute_spot_checks.tsv` |
| 17 | worked examples / countries / calculators agree / differ | 55 / 17 / 26 / 3 | `data/worked_examples.tsv` |
| 18 | statute URLs / with hash / texts included | 465 / 385 / 369 | `statutes/INDEX.tsv` |
| 19 | integrity: statute texts / cache archives matching their sha256 | 369 / 147 | `statutes/texts/`, `raw_cache/MANIFEST.tsv` |
| 20 | reviewer lines cited by open mistakes that resolve in this repository | 1362 of 1363 | `findings/verdict_lines/` |

Steps 13 and 14 use slightly different row sets, as published: step 14 keeps a ready row marked as a duplicate of another
calculator unless it is also on the not-a-calculator list.

## B. The calculator side of the sweeps (offline, Linux or macOS)

```
for f in raw_cache/*.tar.gz; do tar xzf "$f"; done
cat raw_cache/DE.tar.gz.part* | tar xzf -
python3 tools/replay.py AT_haude            # one adapter
python3 tools/replay.py --all               # every adapter with a frozen-bundle sweep
python3 tools/replay.py --all --kept        # the sweeps on the current kept builds
```

`replay.py` runs each recorded test case through the adapter on the cached calculator response, with the network off,
and compares the result with the calculator figures in `data/diffs`. Expected: `different` 0 and `error` 0 per adapter.
Tested on this snapshot for the adapters of AT, AU, EE, GM and NZ (67 adapters): every case the same. Not yet run for
the other countries. The 128 adapters that drive a page in a headless browser need `pip install playwright` and
`playwright install chromium`; the other adapters use the standard library.

## C. The model side and a full sweep (needs the Lean model builds)

1. Get the model builds: `versions/sweep_builds.tsv` names, per sweep, the bundle (`XB4-d14e319b7e90`,
   `XB7-46698e150af8`) or kept build, the binary's sha256 and the
   [lean-tax-models](https://github.com/lexifina/lean-tax-models) commit. Build that commit and check the sha256.
2. Point the tools at them: `LEAN_TAX_KIT` (the directory with the builds' `probe.py` helper) and `CALC_BUNDLE`.
3. `python3 tools/sweep.py <adapter> --no-net` rebuilds `data/diffs/<adapter>.jsonl` from the cache and the model.
   Expected: the same rows as committed.
4. `python3 tools/cluster.py <adapter>` regroups the differences into patterns in `data/queue.tsv`.

Not verified here: the binaries are not included, and compiled binaries may not be bit-identical across toolchains, in
which case compare model outputs with `data/diffs` instead of hashes.

## D. Live re-fetch

`python3 tools/sweep.py <adapter>` without `--no-net` asks the live calculator (one request per 2 s per host; refusals
are recorded and never retried). Calculators change, so answers can differ from the cache. Sites listed in
`registry/cannot_automate.tsv` and `registry/refused.tsv` are not machine-readable or need an account.

## E. Verdicts

Each open mistake in `findings/*.jsonl` carries its inputs, the calculator's output, the statute result, the quotation
with its URL, and `sources`: file and line of every reviewer line behind it under `findings/verdict_lines/`. The rung is
the `status` field. Verdicts are review results and cannot be recomputed; step 20 checks that the cited lines exist.

## Not reproducible from this repository alone

| What | Why | What is needed |
|---|---|---|
| Model figures in the sweeps | compiled Lean builds not included | the builds in `versions/sweep_builds.tsv`, from lean-tax-models |
| Live calculator answers | sites change or refuse | the cache is the record |
| Reviewers' saved evidence files | about 2 GB | listed with sha256 in `findings/EVIDENCE_MANIFEST.tsv` |
| 96 statute texts | PDF, too large, or no held copy | the official URL in `statutes/INDEX.tsv` |
| 1 cited reviewer lines | audit notes kept elsewhere | none |
| Offline replay outside AT, AU, EE, GM, NZ | not yet run | section B |
| Discovery crawl and world estimate | the crawl is not re-run | `registry/discovery/` holds its results |
