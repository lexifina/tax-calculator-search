"""Malaysia: LHDN 2026 PCB/MTD Specification Worked Example (Jadual PCB dan Spesifikasi Data).
URL: https://www.hasil.gov.my/majikan/jadual-pcb-dan-spesifikasi-data/ (kind table / fixed points).
Extracts the official Exhibit 5 steady-state worked example (January/February normal remuneration
without itemized TP1 deductions) from LHDN's 2026 Specification for Monthly Tax Deduction (MTD)
Calculations Using Computerized Calculation (spesifikasi-kaedah-pengiraan-berkomputer-pcb-2026.pdf,
pp. 45-46): Category 3 (married, spouse working, 3 qualifying children), monthly remuneration
RM 5,500.00 (RM 66,000/yr), EPF RM 605.00/mo -> published MTD RM 110.00/mo (RM 1,320.00/yr)."""
import os
import subprocess
import net
from net import FetchError

ID = "MY_flhasilgovmy0"
PAGE_URL = "https://www.hasil.gov.my/majikan/jadual-pcb-dan-spesifikasi-data/"
PDF_URL = "https://www.hasil.gov.my/wp-content/uploads/spesifikasi-kaedah-pengiraan-berkomputer-pcb-2026.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "spesifikasi-kaedah-pengiraan-berkomputer-pcb-2026.pdf")
TXT_PATH = os.path.join(RAW_DIR, "spesifikasi-kaedah-pengiraan-berkomputer-pcb-2026.pdf.txt")

META = {
    "id": ID,
    "country": "MY",
    "tax": "income tax / payroll withholding (PCB/MTD)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "MYR",
    "points": True,
    "headings": {"1100": "annual_mtd_myr"},
    "families": [
        {
            "name": "worked_examples",
            "income_key": "wages",
            "case": {"age": 40, "married": True, "spouse": {"wages": 12000}, "children": [12, 9, 6]},
        }
    ],
    "range": [66000, 66000],
    "step": 1000,
}

INPUTS = {
    "monthly_remuneration_myr": "wages / 12",
    "married_spouse_working": "married + spouse.wages > 0 (Category 3 / KA3)",
    "qualifying_children": "len(children)",
}

_CACHE = None


def _ensure_text():
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(PDF_PATH):
        r = net.fetch(PDF_URL)
        with open(PDF_PATH, "wb") as f:
            f.write(r["body"])
    if not os.path.exists(TXT_PATH):
        subprocess.run(["pdftotext", "-layout", PDF_PATH, TXT_PATH], check=True)
    with open(TXT_PATH, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _case_key(case):
    sp = case.get("spouse") or {}
    return (
        int(round(case.get("wages", 0))),
        bool(case.get("married", False)),
        int(round(sp.get("wages", 0))),
        len(case.get("children") or []),
    )


def _load_points():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    txt = _ensure_text()
    if "RM5,500.00" not in txt or "RM110.00" not in txt or "Category 3 / KA3" not in txt:
        raise FetchError("Failed to verify Exhibit 5 worked example in LHDN 2026 PCB specification PDF")
    case = {
        "wages": 5500 * 12,
        "age": 40,
        "married": True,
        "spouse": {"wages": 12000},
        "children": [12, 9, 6],
    }
    pts_list = [{"family": "worked_examples", "case": case, "amount": 66000, "edges": []}]
    lookup = {_case_key(case): {"annual_mtd_myr": 110.0 * 12, "1100": 110.0 * 12}}
    _CACHE = (pts_list, lookup)
    return _CACHE


def points():
    pts_list, _ = _load_points()
    return list(pts_list)


def run(case):
    _, lookup = _load_points()
    k = _case_key(case)
    if k not in lookup:
        raise FetchError(f"Case {k} not in {ID} fixed points")
    return {
        "outputs": dict(lookup[k]),
        "raw_file": os.path.relpath(PDF_PATH, os.path.dirname(RAW_DIR)),
    }


def snap(x):
    return int(round(x))
