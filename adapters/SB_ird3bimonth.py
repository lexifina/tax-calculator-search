"""Solomon Islands: Inland Revenue Division (IRD) Bi-Monthly PAYE Tax Tables ($30,080 Personal Tax Exemption).
URL: https://www.ird.gov.sb/wp-content/uploads/2025/10/3-Bi-Monthly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf
Statute: Solomon Islands Income Tax Act (Cap. 123), ss. 28, 32, Fifth Schedule.
Fixed-point adapter. Source saved locally in raw/SB_ird3bimonth/table.pdf.
Official 2020- bi-monthly (24 periods/year) PAYE withholding table for personal tax exemption of SBD 30,080 per annum ($1,253.33/period).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "SB_ird3bimonth"
URL = "https://www.ird.gov.sb/wp-content/uploads/2025/10/3-Bi-Monthly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf"

META = {
    "id": ID,
    "country": "SB",
    "tax": "Solomon Islands PAYE Bi-Monthly Tax Table 2020- ($30,080 threshold)",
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
    "note": "Official IRD 3-Bi-Monthly PAYE Tax Tables Book (Threshold $30,080, effective 1 Jan 2020).",
}

INPUTS = {
    "annual gross wages": "wages",
}

EDGES = [30080, 45080, 60080, 90080]

# Sample of official bi-monthly table rows: (bimonthly_taxable_income, bimonthly_tax_deducted)
TABLE_SAMPLE = [
    (500.00, 0.00),
    (1000.00, 0.00),
    (1253.00, 0.00),
    (1253.45, 0.01),
    (1300.00, 5.13),
    (1400.00, 16.13),
    (1500.00, 27.13),
    (1600.00, 38.13),
    (1700.00, 49.13),
    (1800.00, 60.13),
    (1878.00, 68.71),
    (1900.00, 73.73),
    (2000.00, 96.73),
    (2100.00, 119.73),
    (2200.00, 142.73),
    (2300.00, 165.73),
    (2400.00, 188.73),
    (2503.00, 212.42),
    (2600.00, 246.33),
    (2800.00, 316.33),
    (3000.00, 386.33),
    (3200.00, 456.33),
    (3400.00, 526.33),
    (3600.00, 596.33),
    (3753.00, 649.88),
    (3800.00, 668.67),
    (4000.00, 748.67),
    (4200.00, 828.67),
    (4400.00, 908.67),
    (4600.00, 988.67),
    (4800.00, 1068.67),
    (5000.00, 1148.67),
    (5200.00, 1228.67),
    (5400.00, 1308.67),
    (5600.00, 1388.67),
    (5800.00, 1468.67),
    (6000.00, 1548.67),
    (6053.00, 1569.87),
]


def points():
    pts = []
    for fw, ft in TABLE_SAMPLE:
        ann_w = round(fw * 24)
        ann_tx = round(ft * 24, 2)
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
