"""Kanton St. Gallen (CH): Steuerkalkulator Kapitalleistung aus Vorsorge.
URL: https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/kapitalleistung-aus-vorsorge.html
POST endpoint: https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/kapitalleistung-aus-vorsorge.sendCQForm.html
Computes cantonal, communal and direct federal tax on lump-sum pension benefits (Kapitalleistungen aus Vorsorge).
Heading 1100: Total personal income tax (Kantons-, Gemeinde- und direkte Bundessteuer).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_sgkapitallei_2026"
URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/kapitalleistung-aus-vorsorge.html"
POST_URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/kapitalleistung-aus-vorsorge.sendCQForm.html"

META = {
    "url": URL,
    "id": ID,
    "country": "CH",
    "tax": "St. Gallen tax on lump-sum pension capital benefits (Kapitalleistung aus Vorsorge)",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {"1100": "Total Steuern (Kantons-, Gemeinde- und direkte Bundessteuer)"},
    "case_kind": "household",
    "points": True,
    "families": [
        {"name": "single", "income_key": "capitalWithdrawal", "case": {"age": 65, "married": False, "children": [], "household": {"region": "SG"}}},
        {"name": "married", "income_key": "capitalWithdrawal", "case": {"age": 65, "married": True, "children": [], "household": {"region": "SG"}}},
    ],
    "range": [20000, 1000000],
    "step": 10000,
    "edges": [50000, 100000, 200000, 500000],
}

AMTS = [20000, 25000, 30000, 40000, 50000, 60000, 75000, 100000, 125000, 150000, 200000, 250000, 300000, 400000, 500000, 600000, 750000, 1000000]


def points():
    pts = []
    for married in (False, True):
        fam = "married" if married else "single"
        for amt in AMTS:
            pts.append({
                "family": fam,
                "case": {
                    "age": 65,
                    "married": married,
                    "children": [],
                    "household": {"region": "SG", "capitalWithdrawal": amt},
                },
                "amount": amt,
                "edges": [50000, 100000, 200000, 500000],
            })
    return pts

INPUTS = {
    "CapitalPayment": "pension (capital benefit from pension pillar 2/3a)",
    "year": "29 (tax year 2026)",
    "commune": "421 (St. Gallen city)",
    "civilStatus": "1 if single, 2 if married",
    "religionTaxpayer": "4 (andere / keine church tax)",
    "religionSpouse": "4 (andere / keine)",
}


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    amt = int(round((case.get("household") or {}).get("capitalWithdrawal", case.get("capitalWithdrawal", case.get("pension", 0)))))
    married = bool(case.get("married", False))

    params = {
        "action": "save",
        "year": "29",  # 2026
        "yearComparison": "29",
        "commune": "421",  # St. Gallen
        "communeComparison": "421",
        "civilStatus": "2" if married else "1",
        "civilStatusComparison": "2" if married else "1",
        "religionTaxpayer": "4",  # andere / keine
        "religionTaxpayerComparison": "4",
        "religionSpouse": "4",
        "religionSpouseComparison": "4",
        "CapitalPayment": str(amt),
        "CapitalPaymentComparison": "",
        "calculate": "Berechnen",
    }
    headers = {
        "Origin": "https://www.sg.ch",
        "Referer": URL,
    }

    def get():
        st, b = fetch(POST_URL, method="POST", data=params, headers=headers)
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        text = b.decode("utf-8", errors="replace")
        m_kant = re.search(r"Total Kantons- und Gemeindesteuern \*.*?<td class=\"right\">([^<]+)</td>", text, re.DOTALL)
        m_bund = re.search(r"Direkte Bundessteuer \*.*?<td class=\"right\">([^<]+)</td>", text, re.DOTALL)
        if not m_kant:
            raise FetchError("Total Kantons- und Gemeindesteuern not found in response")
        
        kant_str = m_kant.group(1).replace("&#039;", "").replace("'", "").replace(",", "").strip()
        bund_str = m_bund.group(1).replace("&#039;", "").replace("'", "").replace(",", "").strip() if m_bund else "0.00"
        
        kant_val = float(kant_str)
        bund_val = float(bund_str)
        total = round(kant_val + bund_val, 2)
        return {"1100": total}

    return cached(ID, {"params": params}, get, parse)
