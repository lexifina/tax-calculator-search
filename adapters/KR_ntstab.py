"""South Korea: NTS Earned Income Simplified Withholding Tax Table (근로소득 간이세액표).
Source page: https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=6583&cntntsId=7862
Official spreadsheet: https://teht.hometax.go.kr/doc/sf/a/a/%EA%B7%BC%EB%A1%9C%EC%86%8C%EB%93%9D%20%EA%B0%84%EC%9D%B4%EC%84%B8%EC%95%A1%ED%91%9C_2026.03.01.xlsx
(소득세법 시행령 [별표 2] 근로소득 간이세액표, effective 2026-03-01).
Fixed-point table adapter (40 points: 10 published monthly salary rows from 1,000,000 to 10,000,000 KRW/month
x 4 household structures, annualized 12x including 10% local income tax).
"""
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "KR_ntstab"
PAGE_URL = "https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=6583&cntntsId=7862"
XLSX_URL = (
    "https://teht.hometax.go.kr/doc/sf/a/a/"
    "%EA%B7%BC%EB%A1%9C%EC%86%8C%EB%93%9D%20%EA%B0%84%EC%9D%B4%EC%84%B8%EC%95%A1%ED%91%9C_2026.03.01.xlsx"
)
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
XLSX_PATH = os.path.join(RAW_DIR, "table_2026.xlsx")

SAMPLE_MONTHLY_KRW = [
    1_000_000,
    1_500_000,
    2_000_000,
    2_500_000,
    3_000_000,
    4_000_000,
    5_000_000,
    6_500_000,
    8_000_000,
    10_000_000,
]

FAMILIES = [
    {"name": "single", "case": {"age": 35, "married": False, "children": []}},
    {"name": "married_0c", "case": {"age": 35, "married": True, "spouse": {"wages": 0}, "children": []}},
    {"name": "single_2c", "case": {"age": 35, "married": False, "children": [10, 12]}},
    {"name": "married_2c", "case": {"age": 35, "married": True, "spouse": {"wages": 0}, "children": [10, 12]}},
]

META = {
    "id": ID,
    "country": "KR",
    "tax": "NTS Earned Income Simplified Withholding Table (근로소득 간이세액표, 소득세법 시행령 별표 2)",
    "tax_year": "2026 (effective 2026-03-01)",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "KRW",
    "headings": {
        "1100": "12 * (monthly table 소득세 net of Note 3 child credit + 10% 지방소득세 truncated to 10 KRW)",
    },
    "families": FAMILIES,
    "range": [12_000_000, 120_000_000],
    "step": 12_000,
    "points": True,
    "note": (
        "Official 2026.03.01 NTS/HomeTax 근로소득 간이세액표 spreadsheet (소득령 별표2 + 근로소득간이세액표). "
        "40 fixed table points (10 monthly salary rows 1.0M..10.0M KRW x 4 family types), annualized 12x."
    ),
}

INPUTS = {
    "월급여액(천원)": "wages (annual / 12, KRW)",
    "공제대상가족의 수": "1 + married (if spouse wages == 0) + len(children) (1..11)",
    "8세 이상 20세 이하 자녀수": "count of children aged 8..20 (Note 3 monthly credit: 20,830 / 45,830 / +33,330 KRW)",
}

_TABLE_CACHE = None


def _ensure_xlsx():
    if os.path.exists(XLSX_PATH) and os.path.getsize(XLSX_PATH) > 10_000:
        return XLSX_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    code, body = net.fetch(XLSX_URL, headers={"Referer": PAGE_URL})
    if code != 200 or not body or body[:2] != b"PK":
        raise FetchError(f"Failed to download KR_ntstab xlsx: HTTP {code}")
    with open(XLSX_PATH, "wb") as f:
        f.write(body)
    return XLSX_PATH


def _load_table():
    global _TABLE_CACHE
    if _TABLE_CACHE is not None:
        return _TABLE_CACHE
    path = _ensure_xlsx()
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    cols = ["C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M"]
    bands = []
    exact_10m = None
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//a:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("a:si", ns)
        ]
        s2 = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
        for row in s2.findall(".//a:row", ns):
            rno = int(row.get("r"))
            vals = {}
            for c in row.findall("a:c", ns):
                col = "".join(ch for ch in c.get("r") if ch.isalpha())
                v = c.find("a:v", ns)
                if v is not None and v.text is not None:
                    vals[col] = ss[int(v.text)] if c.get("t") == "s" else v.text
            if 5 <= rno <= 650 and "A" in vals and "B" in vals:
                lo = int(float(vals["A"])) * 1000
                hi = int(float(vals["B"])) * 1000
                taxes = [0 if vals.get(col, "-") in ("-", "") else int(float(vals[col])) for col in cols]
                bands.append((lo, hi, taxes))
            elif rno == 651:
                exact_10m = [int(float(vals[col])) for col in cols]
    if not bands or not exact_10m:
        raise FetchError("Failed to parse KR_ntstab sheet2.xml")
    _TABLE_CACHE = (bands, exact_10m)
    return _TABLE_CACHE


def _child_credit_mo(n_chld_8_20):
    if n_chld_8_20 <= 0:
        return 0
    if n_chld_8_20 == 1:
        return 20_830
    if n_chld_8_20 == 2:
        return 45_830
    return 45_830 + (n_chld_8_20 - 2) * 33_330


def _family_counts(case):
    married = bool(case.get("married"))
    sp = case.get("spouse") or {}
    sp_dep = 1 if (married and float(sp.get("wages", 0) or 0) == 0.0) else 0
    raw_ch = case.get("children") or []
    if isinstance(raw_ch, (list, tuple)):
        n_ch = len(raw_ch)
        n_ch_8_20 = sum(
            1
            for a in raw_ch
            if (isinstance(a, dict) and 8 <= int(a.get("age", 10)) <= 20)
            or (not isinstance(a, dict) and 8 <= int(a) <= 20)
        )
    else:
        n_ch = int(raw_ch or 0)
        n_ch_8_20 = n_ch
    fam_cnt = max(1, min(11, 1 + sp_dep + n_ch))
    chld_cnt = max(0, min(n_ch_8_20, fam_cnt - 1))
    return fam_cnt, chld_cnt


def _lookup_monthly_total(mm_snw, fam_cnt, chld_cnt):
    bands, exact_10m = _load_table()
    if mm_snw < bands[0][0]:
        base = 0
    elif mm_snw < 10_000_000:
        base = 0
        for lo, hi, taxes in bands:
            if lo <= mm_snw < hi:
                base = taxes[fam_cnt - 1]
                break
    elif mm_snw == 10_000_000:
        base = exact_10m[fam_cnt - 1]
    else:
        t10 = exact_10m[fam_cnt - 1]
        if mm_snw <= 14_000_000:
            add = (mm_snw - 10_000_000) * 0.98 * 0.35 + 25_000
        elif mm_snw <= 28_000_000:
            add = 1_397_000 + (mm_snw - 14_000_000) * 0.98 * 0.38
        elif mm_snw <= 30_000_000:
            add = 6_610_600 + (mm_snw - 28_000_000) * 0.98 * 0.40
        elif mm_snw <= 45_000_000:
            add = 7_394_600 + (mm_snw - 30_000_000) * 0.40
        elif mm_snw <= 87_000_000:
            add = 13_394_600 + (mm_snw - 45_000_000) * 0.42
        else:
            add = 31_034_600 + (mm_snw - 87_000_000) * 0.45
        base = int(t10 + add) // 10 * 10
    inctx = max(0, base - _child_credit_mo(chld_cnt))
    lcl = (inctx // 100) * 10
    return inctx + lcl


def points():
    _load_table()
    out = []
    for fam in FAMILIES:
        fam_cnt, _ = _family_counts(fam["case"])
        for mm in SAMPLE_MONTHLY_KRW:
            wages = mm * 12
            c = dict(
                fam["case"],
                wages=wages,
                household={
                    "withholdingPeriod": "year",
                    "krMonthlyPay": mm,
                    "withholdingFamily": fam_cnt,
                },
            )
            out.append({"family": fam["name"], "case": c, "amount": wages, "edges": []})
    return out


def run(case):
    wages = snap(case.get("wages", 0))
    mm_snw = int(round(wages / 12.0))
    fam_cnt, chld_cnt = _family_counts(case)
    total_mo = _lookup_monthly_total(mm_snw, fam_cnt, chld_cnt)
    return {
        "outputs": {"1100": int(total_mo * 12)},
        "raw_file": os.path.relpath(XLSX_PATH, os.path.dirname(RAW_DIR)),
    }


def snap(x):
    return int(round(float(x) / 12_000.0)) * 12_000
