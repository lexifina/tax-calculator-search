"""GB — UK High Income Child Benefit Charge (HICBC) calculator (2026/27).

GOV.UK smart answers flow:
  https://www.gov.uk/child-benefit-tax-calculator/y/{children}/2026/no/{income}/no
Computes personal income tax (1100) attributable to the High Income Child Benefit Charge
for individuals with income exceeding £60,000 (with child benefit tapered off between
£60,000 and £80,000).
"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import fetch, FetchError, Refused

ID = "GB_ukchildbene"
URL = "https://www.gov.uk/child-benefit-tax-calculator"

META = {
    "id": ID,
    "country": "UK",
    "tax": "UK High Income Child Benefit Charge (HICBC) calculator",
    "tax_year": "2026-27",
    "model_year": 2026,
    "kind": "html-form",
    "url": URL,
    "currency": "GBP",
    "headings": {
        "1100:High Income Child Benefit Charge": "Estimated High Income Child Benefit Charge",
    },
    "families": [
        {"name": "single_1child", "income_key": "wages", "case": {"age": 35, "children": [5], "household": {"childBenefit": 1433.65, "childBenefitClaimed": True}}},
        {"name": "single_2children", "income_key": "wages", "case": {"age": 35, "children": [5, 10], "household": {"childBenefit": 2378.40, "childBenefitClaimed": True}}},
        {"name": "single_3children", "income_key": "wages", "case": {"age": 35, "children": [3, 7, 12], "household": {"childBenefit": 3323.15, "childBenefitClaimed": True}}},
    ],
    "range": [50000, 100000],
    "step": 500,
    "edges": [60000, 60200, 70000, 80000],
    "law_urls": ["https://www.gov.uk/child-benefit-tax-charge"],
    "law_keywords": ["High Income Child Benefit Charge", "HICBC", "adjusted net income"],
}

INPUTS = {
    "children": "children (number of children claimed, len of children list)",
    "tax_year": "model_year (2026/27)",
    "wages": "wages (adjusted net income)",
}


def snap(x):
    return int(round(x))


def run(case):
    ch = case.get("children", 1)
    if isinstance(ch, list):
        children = len(ch)
    elif isinstance(ch, int):
        children = ch
    else:
        children = 1

    if children <= 0:
        return {"outputs": {"1100:High Income Child Benefit Charge": 0.0}, "raw_file": ""}
    
    amt = max(0, int(round(case.get("wages", 0.0))))
    req_url = f"{URL}/y/{children}/2026/no/{amt}/no"
    key_inputs = {"url": req_url, "children": children, "wages": amt, "year": 2026}

    def get():
        st, body = fetch(req_url)
        if st != 200:
            raise FetchError(f"HTTP {st} from {req_url}")
        return body

    def parse(body_bytes):
        text = body_bytes.decode("utf-8", errors="replace")
        m_no = re.search(r"There is no tax charge if your income is below", text)
        if m_no:
            return {"1100:High Income Child Benefit Charge": 0.0}
        m_charge = re.search(r"The estimated tax charge to pay is £([0-9,]+(?:\.[0-9]{2})?)", text)
        if m_charge:
            val = float(m_charge.group(1).replace(",", "").rstrip("."))
            return {"1100:High Income Child Benefit Charge": val}
        raise FetchError(f"Could not locate tax charge in response from {req_url}")

    return cached(ID, key_inputs, get, parse, ext="html")
