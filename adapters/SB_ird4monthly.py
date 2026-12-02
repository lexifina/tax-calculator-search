"""Solomon Islands: Inland Revenue Division (IRD) Monthly PAYE Tax Tables ($30,080 Personal Tax Exemption).
URL: https://www.ird.gov.sb/wp-content/uploads/2025/10/4-Monthly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf
Statute: Solomon Islands Income Tax Act (Cap. 123), ss. 28, 32, Fifth Schedule.
Fixed-point adapter. Source saved locally in raw/SB_ird4monthly/table.pdf.
Official 2020- monthly (12 periods/year) PAYE withholding table for personal tax exemption of SBD 30,080 per annum ($2,506.67/month).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "SB_ird4monthly"
URL = "https://www.ird.gov.sb/wp-content/uploads/2025/10/4-Monthly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf"

META = {
    "id": ID,
    "country": "SB",
    "tax": "Solomon Islands PAYE Monthly Tax Table 2020- ($30,080 threshold)",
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
    "note": "Official IRD 4-Monthly PAYE Tax Tables Book (Threshold $30,080, effective 1 Jan 2020).",
}

INPUTS = {
    "annual gross wages": "wages",
}

EDGES = [30080, 45080, 60080, 90080]

# Sample of official monthly table rows: (monthly_taxable_income, monthly_tax_deducted)
TABLE_SAMPLE = [
    (1000.00, 0.00),
    (1500.00, 0.00),
    (2000.00, 0.00),
    (2500.00, 0.00),
    (2506.00, 0.00),
    (2506.76, 0.01),
    (2520.00, 1.46),
    (2550.00, 4.76),
    (2600.00, 10.26),
    (2700.00, 21.26),
    (2800.00, 32.26),
    (2900.00, 43.26),
    (3000.00, 54.26),
    (3200.00, 76.26),
    (3400.00, 98.26),
    (3600.00, 120.26),
    (3756.00, 137.43),
    (3800.00, 147.47),
    (4000.00, 193.47),
    (4200.00, 239.47),
    (4400.00, 285.47),
    (4600.00, 331.47),
    (4800.00, 377.47),
    (5000.00, 423.47),
    (5006.00, 424.85),
    (5100.00, 457.67),
    (5300.00, 527.67),
    (5500.00, 597.67),
    (5800.00, 702.67),
    (6100.00, 807.67),
    (6400.00, 912.67),
    (6700.00, 1017.67),
    (7000.00, 1122.67),
    (7300.00, 1227.67),
    (7500.00, 1297.67),
    (7506.00, 1299.77),
    (7550.00, 1317.33),
    (7600.00, 1337.33),
    (7650.00, 1357.33),
]


def points():
    pts = []
    for mw, mt in TABLE_SAMPLE:
        ann_w = round(mw * 12)
        ann_tx = round(mt * 12, 2)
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
