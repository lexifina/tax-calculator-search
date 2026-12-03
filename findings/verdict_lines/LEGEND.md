# Reviewer lines: what each folder is

Every mistake record in `findings/*.jsonl` cites, in `sources`, the file and line of each reviewer line behind it. Those
files are kept here unchanged in order, one folder per review batch. The folder names are batch labels and carry no other
meaning; a record's `job` field can name a sub-batch (for example `b16` or `b52` inside `pattern_judges`).

A line is one reviewer's statement about one calculator result: the inputs, the calculator's figure, the statute figure
with a quotation and its URL, and a verdict. A file named `FINDINGS.jsonl` holds first statements, `RECHECKS.jsonl` and
`REVIEWS.jsonl` hold later reviewers' statements about an earlier one (`rechecked_id` or `id` names it).

| Folder | Kind of review | Lines | Dates (2026) |
|---|---|---|---|
| `b30`, `b31`, `b32`, `b33` | First per-record reviews: a reviewer reads an official calculator, table or worked example against the statute and records each wrong result. `b33/CANDIDATES.jsonl` holds leads it did not write up. | 14, 13, 15, 11 (+3) | before 28 Nov |
| `b46`, `b47` | Same kind of first review, two small batches. | 1, 5 | before 28 Nov |
| `b34`, `b36` | Independent reviews of the earlier findings: each line re-does one finding and says confirmed, unclear or not an error. | 28, 305 | before 28 Nov |
| `b35` | First reviews of a further set of calculators, with the reviewer's own confirmed / unclear grading. | 41 | before 28 Nov |
| `b37` | Senior audit: the five-point re-check (inputs, saved calculator response, statute quotation with URL and date, own arithmetic, tax year) of earlier findings, plus findings of its own. `INHERITED_RECHECKS.jsonl` holds its re-checks of findings made before it. | 75, 15 | 27-28 Nov |
| `b38`, `b39`, `b40`, `b41`, `b42` | Five-point re-checks by reviewers other than the finder (`RECHECKS.jsonl`), and those batches' own new findings (`FINDINGS.jsonl`). | 90, 145, 85+18, 18+79, 2+11 | 28-29 Nov |
| `pattern_judges` | Verdicts on difference patterns from the sweep pipeline: one line per pattern judged, saying withdrawn (with the reason), model error, not verified or confirmed. Lines for calculator-wrong verdicts are repeated in `FINDINGS.jsonl`. | 3,883, 76 | from 29 Nov |
| `b21`, `b22` | Independent re-checks of calculator-wrong pattern verdicts, by a reviewer that did not make the verdict. | 9, 276 | from 29 Nov |
| `senior_audit` | Adjudication of a blind audit of pattern verdicts: five verdicts overturned. | 5 | 30 Nov |
| `b20` | Internal-consistency checks of a calculator against itself (for example a tax that falls when income rises). | 4 | 30 Nov |
| `b60`, `b61`, `b62`, `b63`, `b68`, `b69`, `b70` | Statute spot checks: calculators compared with the statute directly, without the model. | 1, 2, 2, 4, 2, 3, 6 | 1 Dec |
| `b72`, `b73`, `b74`, `b75` | Checks against official worked examples, and one statute adjudication. | 1, 1, 2, 1 | 1 Dec |
| `b76`, `b77`, `b78`, `b79`, `b80`, `b81`, `b82`, `b83`, `b84`, `b85`, `b86`, `b87` | Five-point re-checks (`RECHECKS.jsonl`) by reviewers other than the finder, of findings made earlier: a newer passing re-check replaces an older "not verified" line. | 24, 29, 24, 27, 27, 20, 23, 25, 9, 12, 8, 22 | 2-3 Dec |
| `b88`, `b89`, `b90`, `b91`, `b92`, `b93`, `b99`, `b100`, `b101`, `b102`, `b103`, `b104`, `b105`, `b106`, `b108`, `b110`, `b111`, `b112`, `b113`, `b114` | New first findings from further per-record reviews and statute spot checks (`FINDINGS.jsonl`). | 4, 6, 4, 8, 2, 5, 1, 1, 1, 1, 1, 1, 1, 1, 3, 2, 4, 1, 1, 2 | 2-3 Dec |
| `b29` | Senior second checks of patterns that had one reviewer only: verdict chain and figures re-read, own arithmetic or own run of the calculator where stated. | 23 | 2 Dec |

Notes

- Line numbers are stable: a file is only ever appended to. A later line for the same id replaces an earlier one (latest wins).
- A path in a line that starts with `evidence/` names a saved file of that batch (a calculator response, a page copy).
  Those files are not in this repository; `findings/EVIDENCE_MANIFEST.tsv` lists each with its size and sha256.
- A file name with no URL names a statute copy held outside this repository; the line's URL is the official source.
- Reviewers were automated. A verdict is a review result, not a recomputation; `check.py` checks that every cited line exists.
