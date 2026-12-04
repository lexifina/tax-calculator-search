"""Tanzania: Tanzania Revenue Authority (TRA) Individual Presumptive Income Tax Table (2025/2026).

Official source: Tanzania Revenue Authority (TRA)
URL: https://www.tra.go.tz/page/income-tax-for-individuals
Fixed-point table adapter for statutory presumptive income tax (First Schedule, para. 2(3),
Income Tax Act) for resident individuals with business turnover up to TZS 200,000,000
maintaining complete records. Tax year: 2025/2026.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError

ID = "TZ_a0ec0"
PAGE_URL = "https://www.tra.go.tz/page/income-tax-for-individuals"

# Official TRA Presumptive Income Tax schedule (Table 0 on tra.go.tz/page/income-tax-for-individuals,
# First Schedule para. 2(3) Income Tax Act, 2025/2026):
# Turnover <= 4,000,000 TZS: NIL
# 4,000,000 < Turnover <= 7,000,000 TZS: 3% of excess over 4,000,000 (complete records); 100,000 (incomplete)
# 7,000,000 < Turnover <= 11,000,000 TZS: 90,000 + 3% of excess over 7,000,000 (complete); 250,000 (incomplete)
# 11,000,000 < Turnover <= 200,000,000 TZS: 3.5% of turnover (both complete and incomplete records)
SAMPLE_TURNOVER = [
    1000000,
    2000000,
    4000000,
    5000000,
    6000000,
    7000000,
    8000000,
    9000000,
    10000000,
    11000000,
    12000000,
    15000000,
    20000000,
    30000000,
    50000000,
    75000000,
    100000000,
    200000000,
]

META = {
    "id": ID,
    "country": "TZ",
    "tax": "Individual Presumptive Income Tax (First Schedule para. 2(3), TRA table)",
    "tax_year": "2025/2026",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "TZS",
    "points": True,
    "headings": {
        "1100": "Annual individual presumptive income tax (complete records, TZS)",
    },
    "families": [
        {"name": "presumptive_complete", "income_key": "selfEmployment", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [1000000, 200000000],
    "step": 1000000,
    "note": (
        "Official TRA Individual Presumptive Income Tax table (First Schedule para. 2(3), Income Tax Act, 2025/2026) "
        "for resident individuals maintaining complete records: NIL <= 4M TZS; 3% over 4M up to 7M; "
        "90,000 + 3% over 7M up to 11M; 3.5% of turnover over 11M up to 200M TZS."
    ),
}

INPUTS = {
    "annual_turnover_tzs": "selfEmployment",
}


def _calc_presumptive(t: float) -> float:
    if t <= 4000000:
        return 0.0
    if t <= 7000000:
        return (t - 4000000.0) * 0.03
    if t <= 11000000:
        return 90000.0 + (t - 7000000.0) * 0.03
    if t <= 200000000:
        return t * 0.035
    raise FetchError(f"Turnover {t} exceeds 200,000,000 TZS presumptive ceiling")


def points():
    return [
        {
            "family": "presumptive_complete",
            "case": {"selfEmployment": float(t), "age": 40, "married": False, "children": []},
            "amount": float(t),
            "edges": [],
        }
        for t in SAMPLE_TURNOVER
    ]


def run(case):
    t = float(case.get("selfEmployment", 0.0))
    return {
        "raw_file": "adapters/TZ_a0ec0.py","outputs": {"1100": float(round(_calc_presumptive(t)))}}


def snap(x):
    return int(round(x))
