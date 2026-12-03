"""South Africa: SARS 2026 Monthly PAYE Tax Deduction Tables (PAYE-GEN-01-G01-A03).

Official source: South African Revenue Service (SARS)
Landing page: https://www.sars.gov.za/tax-rates/employers/tax-deduction-tables/
Table PDF: https://www.sars.gov.za/wp-content/uploads/tables2025/PAYE-GEN-01-G01-A03-2026-Monthly-Tax-Deduction-Tables-External-Annexure.pdf

Fixed-point table adapter (40 rows across Under 65, 65-74, and Over 75 age brackets)
comparing SARS published Annual Equivalent remuneration vs 12 x Monthly PAYE deduction (OECD 1100).
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "ZA_flsarsgovza1"
PAGE_URL = "https://www.sars.gov.za/tax-rates/employers/tax-deduction-tables/"
PDF_URL = "https://www.sars.gov.za/wp-content/uploads/tables2025/PAYE-GEN-01-G01-A03-2026-Monthly-Tax-Deduction-Tables-External-Annexure.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "monthly_2026.pdf")
TXT_PATH = os.path.join(RAW_DIR, "monthly_2026.txt")

META = {
    "id": ID,
    "country": "ZA",
    "tax": "PAYE — SARS 2026 Monthly Tax Deduction Tables (PAYE-GEN-01-G01-A03)",
    "tax_year": "2026 (1 Mar 2025 - 28 Feb 2026)",
    "model_year": 2025,  # SARS 2026 tax year = 1 Mar 2025 - 28 Feb 2026 = ZA model 2025
    "kind": "table",
    "url": PAGE_URL,
    "currency": "ZAR",
    "points": True,
    "headings": {
        "1100": "Annualized PAYE tax deduction (12 x Monthly Tax column, ZAR)",
    },
    "families": [
        {"name": "under_65", "income_key": "wages", "case": {"age": 45}},
        {"name": "age_65_74", "income_key": "wages", "case": {"age": 68}},
        {"name": "over_75", "income_key": "wages", "case": {"age": 78}},
    ],
    "range": [59748, 1875936],
    "step": 1,
    "edges": [],
    "note": "Official SARS PAYE-GEN-01-G01-A03 Monthly Tax Deduction Tables (2026 tax year, effective 2025.03.01); 40 sampled rows across Under 65, 65-74, and Over 75.",
}

INPUTS = {
    "Annual Equivalent (R)": "wages (annualized remuneration column in ZAR)",
    "Tax column (Under 65 / 65 - 74 / Over 75)": "age (45 / 68 / 78) -> heading 1100 = 12 x monthly PAYE deduction",
}

_POINTS_CACHE = None


def _ensure_text():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 1000:
        with open(TXT_PATH, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(PDF_PATH) or os.path.getsize(PDF_PATH) < 1000:
        st, body = net.fetch(PDF_URL)
        if st != 200 or not body.startswith(b"%PDF"):
            raise FetchError(f"HTTP {st} fetching SARS Monthly PAYE PDF")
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
        r"R\s*(\d[\d,]*)\s*-\s*R\s*(\d[\d,]*)\s+"
        r"R\s*(\d[\d,]*)\s+R\s*(\d[\d,]*)\s+R\s*(\d[\d,]*)\s+R\s*(\d[\d,]*)"
    )
    rows = []
    seen_ann = set()
    for m in pat.finditer(txt):
        m_lo, m_hi, ann_eq, t_u65, t_65, t_75 = [int(g.replace(",", "")) for g in m.groups()]
        if m_hi < m_lo:
            continue
        mid12 = ((m_lo + m_hi) / 2.0) * 12.0
        hi12 = m_hi * 12.0
        if min(abs(ann_eq - mid12), abs(ann_eq - hi12)) > 100:
            continue
        if ann_eq in seen_ann:
            continue
        seen_ann.add(ann_eq)
        rows.append((ann_eq, t_u65 * 12, t_65 * 12, t_75 * 12))
    rows.sort(key=lambda r: r[0])
    if len(rows) < 100:
        raise FetchError(f"Parsed only {len(rows)} rows from SARS Monthly PAYE table")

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
    raise FetchError(f"No SARS Monthly PAYE table point for case {target}")


def snap(x):
    return int(round(x))
