"""Adapter for Japan National Tax Agency (NTA) 2026 (Reiwa 8) Salary Withholding Tax Table (令和8年分 源泉徴収税額表 月額表 & 設例).

Official source: https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/data/all.pdf
(Linked from https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/01.htm)
Extracts the two published salary worked examples (設例 on pp. 21-22: 甲欄 2 dependents at 420,000 JPY/mo gross
with 63,400 JPY/mo social insurance -> 7,020 JPY/mo tax, and 乙欄 at 80,750 JPY/mo gross with 0 social insurance ->
2,473 JPY/mo tax) plus 36 fixed points (12 brackets x 3 household families: 甲欄 0, 1, 2 dependents) parsed via
pdftotext -layout from pages 1-7 (月額表) under the reformed Reiwa 8 (2026) withholding schedule (threshold 105,000 JPY/mo).
"""
import os
import re
import subprocess

import net
from net import FetchError

ID = "JP_flntagojp1"
URL = "https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/data/all.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "all.pdf")
TXT_PATH = os.path.join(RAW_DIR, "all.txt")

# Target bracket lower bounds (JPY/month after SI) sampled across pages 1-7 of 令和8年分 月額表
SAMPLE_LO = [
    105000, 125000, 155000, 195000, 230000, 272000,
    314000, 356000, 410000, 500000, 620000, 730000,
]

META = {
    "id": ID,
    "country": "JP",
    "tax": "Payroll withholding tax — NTA Reiwa 8 (2026) Monthly Table (令和8年分 源泉徴収税額表 月額表) & Worked Examples",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "JPY",
    "points": True,
    "headings": {
        "1100": "Annualized national withholding income tax incl. 2.1% reconstruction surtax (12 x monthly table JPY)",
    },
    "families": [
        {"name": "worked_examples", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [17]}},
        {"name": "kou_0dep_single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "kou_1dep_married", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}},
        {"name": "kou_2dep_married_1c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [17]}},
    ],
    "range": [969000, 8760000],
    "step": 12000,
    "note": (
        "Official NTA Reiwa 8 (2026) Withholding Tax Table (令和8年分 源泉徴収税額表, all.pdf). "
        "Includes the two published monthly salary worked examples (pp. 21-22: 甲欄 420,000 JPY/mo gross less 63,400 JPY/mo SI = "
        "356,600 JPY/mo -> 7,020 JPY/mo tax; 乙欄 80,750 JPY/mo gross with 0 SI -> 2,473 JPY/mo tax) plus 12 brackets x 3 families "
        "from 月額表 甲欄 (0, 1, 2 dependents; table brackets represent monthly salary after social insurance deduction, annualized x12). "
        "Excludes municipal/prefectural inhabitant tax (住民税)."
    ),
}

INPUTS = {
    "monthly_salary_jpy": "wages / 12",
    "dependents_count": "int(married) + count(children >= 16)",
}

_CACHE = None


def _ensure_text():
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(PDF_PATH) or os.path.getsize(PDF_PATH) < 10000:
        st, body = net.fetch(URL)[:2]
        if st != 200 or not body.startswith(b"%PDF"):
            raise FetchError(f"HTTP {st} fetching {URL}")
        with open(PDF_PATH, "wb") as f:
            f.write(body)
    if not os.path.exists(TXT_PATH) or os.path.getsize(TXT_PATH) < 1000:
        subprocess.run(["pdftotext", "-layout", PDF_PATH, TXT_PATH], check=True)
    with open(TXT_PATH, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _case_key(case):
    hh = case.get("household") or {}
    return (
        int(round(case["wages"])),
        bool(case.get("married", False)),
        len(case.get("children") or []),
        hh.get("withholdingTable", "kou"),
    )


def _load_points():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    txt = _ensure_text()
    pages = txt.split("\x0c")

    # Parse pages 1-7 monthly table rows (PDF pages 2..8): lo hi k0 k1 k2 k3 k4 k5 k6 k7 otsu
    row_re = re.compile(
        r"^\s*(\d{2,3},\d{3})\s+(\d{2,3},\d{3})\s+"
        r"(\d[\d,]*)\s+(\d[\d,]*)\s+(\d[\d,]*)\s+(\d[\d,]*)\s+"
        r"(\d[\d,]*)\s+(\d[\d,]*)\s+(\d[\d,]*)\s+(\d[\d,]*)\s+(\d[\d,]*)\s*$",
        re.MULTILINE,
    )
    brackets = {}
    for m in row_re.finditer("\n".join(pages[1:8])):
        vals = [int(g.replace(",", "")) for g in m.groups()]
        lo, hi = vals[0], vals[1]
        if lo < hi and lo not in brackets:
            brackets[lo] = (lo, hi, vals[2], vals[3], vals[4], vals[10])

    # Verify worked example 1 (p. 21: 420,000 gross, 63,400 SI -> 356,600 in [356,000, 359,000) -> 7,020)
    if 356000 not in brackets or brackets[356000][4] != 7020:
        raise FetchError("Failed to verify NTA Reiwa 8 worked example 1 (356,000..359,000 甲 2人 = 7,020)")
    # Verify worked example 2 text (p. 22: 80,750 * 3.063% = 2,473)
    if "2, 473円" not in txt and "2,473円" not in txt:
        raise FetchError("Failed to verify NTA Reiwa 8 worked example 2 (80,750 -> 2,473)")

    pts_list = []
    lookup = {}

    def _add(fam, case, tax_mo):
        w = int(round(case["wages"]))
        k = _case_key(case)
        out = {"1100": tax_mo * 12}
        lookup[k] = out
        pts_list.append({"family": fam, "case": case, "amount": w, "edges": []})

    # Published Worked Example 1 (p. 21, 甲欄 2 dependents, gross 420,000/mo, SI 63,400/mo)
    _add(
        "worked_examples",
        {
            "wages": 420000 * 12,
            "age": 40,
            "married": True,
            "spouse": {"wages": 0},
            "children": [17],
            "household": {
                "withholdingPeriod": "year",
                "jpMonthlyPay": 420000,
                "jpMonthlySocialInsurance": 63400,
                "withholdingDependents": 2,
            },
        },
        7020,
    )
    # Published Worked Example 2 (p. 22, 乙欄 no declaration, gross 80,750/mo, SI 0)
    _add(
        "worked_examples",
        {
            "wages": 80750 * 12,
            "age": 40,
            "married": False,
            "children": [],
            "household": {
                "withholdingPeriod": "year",
                "jpMonthlyPay": 80750,
                "jpMonthlySocialInsurance": 1,  # 2 Dec: 0 is read by the model as absent (it then deducts its own estimate); the table input is pay after social insurance
                "withholdingDependents": 0,
                "withholdingTable": "otsu",
            },
        },
        2473,
    )

    fams = [
        ("kou_0dep_single", {"age": 40, "married": False, "children": []}, 2),
        ("kou_1dep_married", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}, 3),
        ("kou_2dep_married_1c", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [17]}, 4),
    ]
    sorted_br = sorted(brackets.values(), key=lambda x: x[0])
    for fam_name, base_case, col_idx in fams:
        for target_mo in SAMPLE_LO:
            br = next((b for b in sorted_br if b[0] <= target_mo < b[1]), None)
            if br is None:
                raise FetchError(f"No bracket covering {target_mo} in JP_flntagojp1 table")
            lo, hi = br[0], br[1]
            mid_mo = (lo + hi) // 2
            dep = col_idx - 2
            c = dict(
                base_case,
                wages=mid_mo * 12,
                household={
                    "withholdingPeriod": "year",
                    "jpMonthlyPay": mid_mo,
                    "jpMonthlySocialInsurance": 1,  # 2 Dec: 0 is read by the model as absent (it then deducts its own estimate); the table input is pay after social insurance
                    "withholdingDependents": dep,
                },
            )
            _add(fam_name, c, br[col_idx])

    _CACHE = (pts_list, lookup)
    return _CACHE


def points():
    pts_list, _ = _load_points()
    return list(pts_list)


def run(case):
    _, lookup = _load_points()
    k = _case_key(case)
    if k not in lookup:
        raise FetchError(f"Case {k} not in JP_flntagojp1 fixed points")
    return {
        "outputs": dict(lookup[k]),
        "raw_file": os.path.relpath(PDF_PATH, os.path.dirname(RAW_DIR)),
    }


def snap(x):
    return int(round(x))
