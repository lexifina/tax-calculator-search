"""Solomon Islands: Inland Revenue Division (IRD) Fortnightly PAYE Tax Tables (0,080 Personal Tax Exemption).
URL: https://www.ird.gov.sb/wp-content/uploads/2025/10/2-Fortnightly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf
Statute: Solomon Islands Income Tax Act (Cap. 123), ss. 28, 32, Fifth Schedule.
Fixed-point adapter. Source saved locally in raw/SB_ird2fortnigh/table.pdf.
Official 2020- fortnightly PAYE withholding table for personal tax exemption of SBD 30,080 per annum (156.92/fortnight).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "SB_ird2fortnigh"
URL = "https://www.ird.gov.sb/wp-content/uploads/2025/10/2-Fortnightly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf"

META = {
    "id": ID,
    "country": "SB",
    "tax": "Solomon Islands PAYE Fortnightly Tax Table 2020- (0,080 threshold)",
    "tax_year": "2020-",
    "model_year": 2025,
    "kind": "pdf-example",
    "case_kind": "household",
    "points": True,
    "currency": "SBD",
    "url": URL,
    "headings": {
        "1100": "Solomon Islands PAYE income tax withholding (annualized)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35, "married": False, "children": []}},
    ],
    "range": [10000, 160000],
    "step": 1000,
    "edges": [30080, 45080, 60080, 90080],
    "note": "Official IRD 2-Fortnightly PAYE Tax Tables Book (Threshold 0,080, effective 1 Jan 2020).",
}

INPUTS = {
    "annual gross wages": "wages",
}

EDGES = [30080, 45080, 60080, 90080]

# Sample of official fortnightly table rows: (fortnightly_taxable_income, fortnightly_tax_deducted)
TABLE_SAMPLE = [
    (500.00, 0.00),
    (1000.00, 0.00),
    (1156.00, 0.00),
    (1157.05, 0.01),
    (1297.00, 15.41),
    (1437.50, 30.86),
    (1578.00, 46.32),
    (1718.50, 61.77),
    (1859.00, 92.25),
    (1999.50, 124.56),
    (2140.50, 156.99),
    (2281.50, 189.42),
    (2422.50, 235.26),
    (2563.50, 284.61),
    (2704.50, 333.96),
    (2845.50, 383.31),
    (2986.50, 432.66),
    (3127.50, 482.01),
    (3268.50, 531.36),
    (3409.50, 580.71),
    (3550.50, 634.35),
    (3691.50, 690.75),
    (3832.50, 747.15),
    (3973.50, 803.55),
    (4114.50, 859.95),
    (4255.50, 916.35),
    (4396.50, 972.75),
    (4537.50, 1029.15),
    (4678.50, 1085.55),
    (4819.50, 1141.95),
    (4960.50, 1198.35),
    (5101.50, 1254.75),
    (5242.50, 1311.15),
    (5383.50, 1367.55),
    (5524.50, 1423.95),
    (5665.50, 1480.35),
    (5806.50, 1536.75),
    (5956.50, 1596.75)
]


def points():
    pts = []
    for fw, ft in TABLE_SAMPLE:
        ann_w = round(fw * 26)
        ann_tx = round(ft * 26, 2)
        pts.append(
            F.pt(
                "employee",
                {"wages": ann_w, "age": 35, "married": False, "children": []},
                ann_w,
                {"1100": ann_tx},
                EDGES,
            )
        )
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name="table.pdf")


def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    taxable = max(0.0, w - 30080.0)
    brackets = [(15000.0, 0.11), (30000.0, 0.23), (60000.0, 0.35), (None, 0.40)]
    ann_tx = F.brackets(taxable, brackets)
    raw_path = os.path.join(F.raw_dir(ID), "table.pdf")
    return {
        "outputs": {"1100": float(round(ann_tx, 2))},
        "raw_file": raw_path,
    }


def snap(x):
    return int(round(x))
