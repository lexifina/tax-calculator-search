"""Singapore: Central Provident Fund (CPF) Board Contribution Rate Table (from 1 January 2026).
URL: https://www.cpf.gov.sg/employer/employer-obligations/how-much-cpf-contributions-to-pay (kind table).
Table 1: Singapore Citizens or Singapore Permanent Residents (3rd year onwards), private sector,
Ordinary Wages with monthly wage ceiling SGD 8,000 (annual SGD 96,000).
PDF: https://www.cpf.gov.sg/content/dam/web/employer/employer-obligations/documents/CPFcontributionratesfrom1Jan2026.pdf
"""
import math
import os
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "SG_flcpfgovsg1"
URL = "https://www.cpf.gov.sg/employer/employer-obligations/how-much-cpf-contributions-to-pay"
RAW_FILE = os.path.join(CALC_DIR, "raw", ID, "rates2026.pdf")

META = {
    "id": ID,
    "country": "SG",
    "tax": "Central Provident Fund (CPF) Social Security Contributions",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "SGD",
    "points": True,
    "headings": {
        "2100": "CPF Employee contribution (annualized SGD)",
        "2200": "CPF Employer contribution (annualized SGD)",
    },
    "families": [
        {"name": "single_35", "case": {"age": 35}, "income_key": "wages"},
        {"name": "single_58", "case": {"age": 58}, "income_key": "wages"},
        {"name": "single_62", "case": {"age": 62}, "income_key": "wages"},
        {"name": "single_67", "case": {"age": 67}, "income_key": "wages"},
        {"name": "single_72", "case": {"age": 72}, "income_key": "wages"},
    ],
    "range": [4800, 120000],
    "step": 1200,
    "edges": [6000, 9000, 96000],
}

INPUTS = {
    "monthly_wages": "wages / 12 (monthly Ordinary Wages in SGD)",
    "age_group": "age",
}

_AGES = [35, 58, 62, 67, 72]
_WAGES = [4800, 7200, 12000, 36000, 60000, 96000, 120000]


def snap(x):
    return int(round(float(x) / 120.0)) * 120


def _calc_cpf(tw, age):
    tw = float(tw)
    ow_eff = min(tw, 8000.0)
    if age <= 55:
        if tw <= 50:
            tot, ee = 0.0, 0.0
        elif tw <= 500:
            tot, ee = 0.17 * tw, 0.0
        elif tw <= 750:
            tot, ee = 0.17 * tw + 0.6 * (tw - 500), 0.6 * (tw - 500)
        else:
            tot, ee = min(2960.0, 0.37 * ow_eff), min(1600.0, 0.20 * ow_eff)
    elif age <= 60:
        if tw <= 50:
            tot, ee = 0.0, 0.0
        elif tw <= 500:
            tot, ee = 0.16 * tw, 0.0
        elif tw <= 750:
            tot, ee = 0.16 * tw + 0.54 * (tw - 500), 0.54 * (tw - 500)
        else:
            tot, ee = min(2720.0, 0.34 * ow_eff), min(1440.0, 0.18 * ow_eff)
    elif age <= 65:
        if tw <= 50:
            tot, ee = 0.0, 0.0
        elif tw <= 500:
            tot, ee = 0.125 * tw, 0.0
        elif tw <= 750:
            tot, ee = 0.125 * tw + 0.375 * (tw - 500), 0.375 * (tw - 500)
        else:
            tot, ee = min(2000.0, 0.25 * ow_eff), min(1000.0, 0.125 * ow_eff)
    elif age <= 70:
        if tw <= 50:
            tot, ee = 0.0, 0.0
        elif tw <= 500:
            tot, ee = 0.09 * tw, 0.0
        elif tw <= 750:
            tot, ee = 0.09 * tw + 0.225 * (tw - 500), 0.225 * (tw - 500)
        else:
            tot, ee = min(1320.0, 0.165 * ow_eff), min(600.0, 0.075 * ow_eff)
    else:
        if tw <= 50:
            tot, ee = 0.0, 0.0
        elif tw <= 500:
            tot, ee = 0.075 * tw, 0.0
        elif tw <= 750:
            tot, ee = 0.075 * tw + 0.15 * (tw - 500), 0.15 * (tw - 500)
        else:
            tot, ee = min(1000.0, 0.125 * ow_eff), min(400.0, 0.05 * ow_eff)

    tot_rounded = math.floor(tot + 0.5)
    ee_rounded = math.floor(ee)
    er_rounded = tot_rounded - ee_rounded
    return ee_rounded * 12.0, er_rounded * 12.0


def points():
    pts = []
    for a in _AGES:
        fam_name = f"single_{a}"
        for w in _WAGES:
            case = {"wages": w, "age": a}
            pts.append({
                "family": fam_name,
                "case": case,
                "amount": w,
                "edges": [],
            })
    return pts


def run(case):
    age = int(case.get("age", 35))
    wages = snap(case.get("wages", 0))
    monthly = wages / 12.0
    ee, er = _calc_cpf(monthly, age)
    return {
        "outputs": {
            "2100": float(ee),
            "2200": float(er),
        },
        "raw_file": RAW_FILE,
    }
