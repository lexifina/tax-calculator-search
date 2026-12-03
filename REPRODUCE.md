# Reproduce

Everything below runs from the repository root. Figures are those of the 3 December 2026 snapshot.

## A. Headline figures from the committed data (offline, seconds)

```
python check.py
```

Python 3.9 or later, standard library only (snapshot made with Python 3.12.3). It recomputes each figure and compares it
with `EXPECTED.json`; exit code 0 and `OK` mean every figure matches.

| Step | Figure | Expected | Computed from |
|---|---|---|---|
| 1 | registry rows / distinct URLs / country codes | 2,691 / 2,169 / 155 | `registry/registry.tsv` (UK and GB counted as one) |
| 2 | rows by status: ready / not a calculator / model gap / refused / login / manual / old year / to write | 955 / 841 / 402 / 49 / 7 / 24 / 278 / 135 | `registry/registry.tsv`, column `adapter_status` |
| 3 | test cases compared / differing | 72,446 / 33,279 | `data/diffs/*.jsonl` of ready adapters, one per URL |
| 4 | adapters matching the model in every case | 360 of 875 | same |
| 5 | difference patterns / adapters with one | 2,455 / 507 | `data/queue.tsv` |
| 6 | patterns judged / not judged yet | 2,435 / 20 (20 held) | `data/queue.tsv`, column `status` |
| 7 | patterns judged calculator-wrong | 52 in 23 calculators | `data/queue.tsv` |
| 8 | open mistakes / calculators / countries | 345 / 278 / 84 | the four rung files in `findings/` |
| 9 | confirmed mistakes / calculators / countries | 296 / 234 / 76 | `findings/confirmed.jsonl` (298 lines; a record merged into another is left out) |
| 10 | senior-audited / second-checked / found | 6 / 25 / 18 | `findings/senior_audited.jsonl`, `second_checked.jsonl`, `found_unchecked.jsonl` |
| 11 | not counted as open: put down to the model / not settled | 269 / 1 | `findings/model_errors.jsonl`, `findings/unsettled.jsonl` |
| 12 | withdrawn / duplicates / all records | 2,387 / 72 / 3,076 | `findings/withdrawn.tsv`, `duplicates_of_open.tsv` |
| 13 | share of value with a ready adapter | 0.927 | `registry/`, `tools/priority.py` |
| 14 | value under a working check: frozen bundle / kept builds | 0.704 / 0.697 | `data/diffs`, `data/diffs_kept`, `data/adapters_on_repair_list.tsv` |
| 15 | verifier: re-check lines passed / distinct mistakes passed | 394 of 1,211 / 308 of 340 | `findings/verifier.jsonl` |
| 16 | statute spot checks: calculators / agree / wrong / adapter wrong / unclear | 393 / 256 / 32 / 12 / 114 | `data/statute_spot_checks.tsv` |
| 17 | worked examples / countries / calculators agree / differ | 55 / 17 / 26 / 3 | `data/worked_examples.tsv` |
| 18 | statute URLs / with hash / texts included | 551 / 392 / 372 | `statutes/INDEX.tsv` |
| 19 | integrity: statute texts / cache archives matching their sha256 | 372 / 149 | `statutes/texts/`, `raw_cache/MANIFEST.tsv` |
| 20 | reviewer lines cited by open mistakes that resolve in this repository | 1,254 of 1,254 | `findings/verdict_lines/` |

How the lowest rung is split (steps 10 and 11): a record with one reviewer's verdict only is read by its last verdict
text. "confirmed" keeps it in `found_unchecked.jsonl` (the calculator is said to be wrong); "model error" puts it in
`model_errors.jsonl`; "not verified", "unclear" or no verdict word puts it in `unsettled.jsonl`. Records from the earlier
per-record reviews only ever claimed a calculator mistake and stay in `found_unchecked.jsonl`. `check.py` asserts that
every record is in the file its verdict text belongs to.

Steps 13 and 14 use slightly different row sets, as the figures were first published: step 14 keeps a ready row marked as
a duplicate of another calculator unless it is also triaged as not a calculator (`registry/status_reasons.tsv`, column
`triage_category`).

## B. The calculator side of the sweeps (offline, Linux or macOS)

```
for f in raw_cache/[A-Z]*.tar.gz raw_cache/misc.tar.gz; do tar xzf "$f"; done
cat raw_cache/DE.tar.gz.part* | tar xzf -
tar xzf raw_cache/supplement_20261202.tar.gz     # files cached after the first snapshot
cat raw_cache/supplement_20261203.tar.gz.part* | tar xzf -     # last: files cached after that
python3 tools/replay.py AT_haude            # one adapter
python3 tools/replay.py --all               # every adapter with a frozen-bundle sweep
python3 tools/replay.py --all --kept        # the sweeps on the current kept builds
```

`replay.py` runs each recorded test case through the adapter on the cached calculator response, with the network switch
off, and compares the result with the calculator figures in `data/diffs` (or `data/diffs_kept`).

Result of running it on the 2 December 2026 snapshot (Linux, from a clean copy of the repository with the archives
unpacked as above); it has not been re-run on the 3 December snapshot, so the figures below are those of 2 December. Per adapter: `data/replay_results.tsv`; per country: `data/replay_by_country.tsv`.

| Sweep set | Adapters replayed | Every case the same | Differs | No comparable case | One case in error | Not replayed |
|---|---|---|---|---|---|---|
| Current kept builds (`--kept`) | 707 | 697 (35,748 cases, all the same) | 0 | 10 | 0 | 63 |
| Frozen bundle | 725 | 637 | 59 | 27 | 2 | 65 |

- **Kept builds**: every replayed case reproduces, in all 110 countries with a sweep.
- **Frozen bundle**: 33,680 of 36,364 cases reproduce. The 59 adapters that differ were edited after their frozen-bundle
  sweep was stored (their kept-build sweep is newer and reproduces). For 55 of them the figures are the same and only the
  heading label changed (2,509 cases: for example `1100` became `1100:@state` for a US state income tax). In the other
  four, figures differ or a response is not in the cache: `GH_grapayasyou` (66 cases differ, 21 not cached), `ES_aeat`
  (6 differ, 53 not cached), `US_marylandtaxes` (26 differ), `CH_necalculette` (1 differs). 45 of the 59 are US state
  adapters; the others are in BR, CA, CH, ES, FI, FR, GB, GH, JP and NO.
- **One case in error**: `JP_flntagojp1` (37 of 38 the same) and `PL_zuskalkulator` (118 of 119).
- **Not replayed**: 62 adapters (65 with a frozen-bundle sweep) start a headless browser without checking the network
  switch, so they could not be run with a guarantee that nothing is fetched; one kept sweep file has no adapter file.
  They are listed in `data/replay_results.tsv` (DE 11, FR 10, RW 5, HR 3 and 26 other countries with 1 to 4 each). These
  adapters need `pip install playwright` and `playwright install chromium`; the others use the standard library.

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
are recorded in `out/refused.tsv` and never retried). Calculators change, so answers can differ from the cache. Rows
with `adapter_status` refused or login in `registry/registry.tsv` are not machine-readable or need an account; the reason is in
`registry/status_reasons.tsv`.

## E. Verdicts

Each open mistake in `findings/*.jsonl` carries its inputs, the calculator's output, the statute result, the quotation
with its URL, and `sources`: file and line of every reviewer line behind it under `findings/verdict_lines/`
(`LEGEND.md` there says what each folder is). The rung is the `status` field. Verdicts are review results and cannot be
recomputed; step 20 checks that the cited lines exist.

## Not reproducible from this repository alone

| What | Why | What is needed |
|---|---|---|
| Model figures in the sweeps | compiled Lean builds not included | the builds in `versions/sweep_builds.tsv`, from lean-tax-models |
| Live calculator answers | sites change or refuse | the cache is the record |
| Reviewers' saved evidence files | about 2 GB | listed with sha256 in `findings/EVIDENCE_MANIFEST.tsv` |
| 179 statute texts | PDF, too large, or no held copy | the official URL in `statutes/INDEX.tsv` |
| Statute copies named by file name only in notes and adapters | held outside this repository | the official URL beside the name |
| Offline replay of 62 browser-driven adapters | no network switch in the adapter | run them in a sandbox without network |
| 59 frozen-bundle sweep files as stored | the adapter was edited after the sweep | the kept-build sweep of the same adapter |
| Discovery crawl and world estimate | the crawl is not re-run | `registry/discovery/` holds its results |
