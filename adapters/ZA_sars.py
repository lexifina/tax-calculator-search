"""South Africa: SARS 2027 Weekly Tax Deduction Tables (PAYE-GEN-01-G01-A01).
URL: https://www.sars.gov.za/wp-content/uploads/Docs/PAYE/Tables/tables2026/PAYE-GEN-01-G01-A01-Weekly-Tax-Deduction-Tables-2027-External-Annexure.pdf
Fixed-point adapter (up to 40 table rows across Under 65, 65-74, and Over 75 age brackets)
comparing SARS published Annual Equivalent remuneration vs 52 x Weekly PAYE deduction (OECD 1100)."""
import os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "ZA_sars"
URL = "https://www.sars.gov.za/wp-content/uploads/Docs/PAYE/Tables/tables2026/PAYE-GEN-01-G01-A01-Weekly-Tax-Deduction-Tables-2027-External-Annexure.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "source.pdf")
TXT_PATH = os.path.join(RAW_DIR, "source.txt")

META = {
    "id": ID,
    "country": "ZA",
    "tax": "Personal Income Tax — SARS 2027 Weekly PAYE Tax Deduction Tables",
    "tax_year": "2027 (1 Mar 2026 - 28 Feb 2027)",
    "model_year": 2026,
    "kind": "pdf-example",
    "url": URL,
    "currency": "ZAR",
    "points": True,
    "headings": {
        "1100": "Annualized PAYE tax deduction (52 x Weekly Tax column, ZAR)",
    },
    "families": [
        {"name": "under_65", "income_key": "wages", "case": {"age": 45}},
        {"name": "age_65_74", "income_key": "wages", "case": {"age": 68}},
        {"name": "over_75", "income_key": "wages", "case": {"age": 78}},
    ],
    "range": [59748, 1733888],
    "step": 1,
    "edges": [],
    "note": "Official SARS PAYE-GEN-01-G01-A01 Weekly Tax Deduction Tables (2027 tax year, effective 1 March 2026); 40 sampled rows across the 3 statutory age brackets.",
}

INPUTS = {
    "Annual Equivalent (R)": "wages (annualized remuneration column in ZAR)",
    "Tax column (Under 65 / 65 - 74 / Over 75)": "age (45 / 68 / 78) -> heading 1100 = 52 x weekly PAYE deduction",
}

_POINTS_CACHE = None


def _ensure_text():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 1000:
        with open(TXT_PATH, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(PDF_PATH) or os.path.getsize(PDF_PATH) < 1000:
        body, status, _ = net.fetch(URL, method="GET", timeout=45)
        if status != 200 or not body.startswith(b"%PDF"):
            raise FetchError(f"HTTP {status} fetching SARS PDF")
        with open(PDF_PATH, "wb") as f:
            f.write(body)
    subprocess.run(["pdftotext", "-layout", PDF_PATH, TXT_PATH], check=True)
    with open(TXT_PATH, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _load_points():
    global _POINTS_CACHE
    if _POINTS_CACHE is not None:
        return _POINTS_CACHE
    txt = _ensure_text()
    pat = re.compile(
        r"R\s*(\d[\d ]*?)\s*-\s*R\s*(\d[\d ]*?)\s+"
        r"R\s*(\d[\d ]*?)\s+R\s*(\d[\d ]*?)\s+R\s*(\d[\d ]*?)\s+R\s*(\d+(?: \d{3})*)"
    )
    rows = []
    seen_ann = set()
    for m in pat.finditer(txt):
        wk_lo, wk_hi, ann_eq, t_u65, t_65, t_75 = [int(g.replace(" ", "")) for g in m.groups()]
        if wk_hi < wk_lo:
            continue
        # Verify Annual Equivalent matches weekly band * 52 (within rounding)
        mid52 = ((wk_lo + wk_hi) / 2.0) * 52.0
        hi52 = wk_hi * 52.0
        if min(abs(ann_eq - mid52), abs(ann_eq - hi52)) > 200:
            continue
        if ann_eq in seen_ann:
            continue
        seen_ann.add(ann_eq)
        rows.append((ann_eq, t_u65 * 52, t_65 * 52, t_75 * 52))
    rows.sort(key=lambda r: r[0])
    if len(rows) < 100:
        raise FetchError(f"Parsed only {len(rows)} rows from SARS table")

    def sample_indices(n_total, k):
        return [round(i * (n_total - 1) / (k - 1)) for i in range(k)]

    pts = []
    for fam_name, age, col_idx, k in (
        ("under_65", 45, 1, 16),
        ("age_65_74", 68, 2, 12),
        ("over_75", 78, 3, 12),
    ):
        for idx in sample_indices(len(rows), k):
            ann_eq = rows[idx][0]
            tax_ann = float(rows[idx][col_idx])
            pts.append({
                "family": fam_name,
                "case": {"age": age, "wages": ann_eq},
                "amount": ann_eq,
                "edges": [],
                "outputs": {"1100": tax_ann},
            })
    _POINTS_CACHE = pts
    return pts


def points():
    return [
        {"family": p["family"], "case": dict(p["case"]), "amount": p["amount"], "edges": []}
        for p in _load_points()
    ]


def _key(case):
    return (int(case.get("age", 45)), int(round(case["wages"])))


def run(case):
    target = _key(case)
    for p in _load_points():
        if _key(p["case"]) == target:
            return {"outputs": dict(p["outputs"]), "raw_file": PDF_PATH}
    raise FetchError(f"No SARS table point for case {target}")


def snap(x):
    return int(round(x))
