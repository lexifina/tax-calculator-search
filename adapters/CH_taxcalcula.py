"""Switzerland (Valais / VS): Online withholding tax calculator (taxcalculator.apps.vs.ch/home/source).
REST endpoint at /svc/api/v1/calculate/source. Kind json-api.
Computes cantonal, communal, and direct federal withholding tax at source for natural persons (2026).
Heading: 1100 (total withholding tax: canton + commune + federation, annualised = monthly * 12).
"""
import os, sys, json, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_taxcalcula"
URL = "https://taxcalculator.apps.vs.ch/"
API_URL = "https://taxcalculator.apps.vs.ch/svc/api/v1/calculate/source"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Valais withholding tax at source (impôt à la source 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "json-api",
    "currency": "CHF",
    "headings": {"1100": "Total impôt à la source annualisé (canton, commune, confédération)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"region": "VS", "married": False, "children": []}},
        {"name": "married_0children", "income_key": "wages", "case": {"region": "VS", "married": True, "children": []}},
        {"name": "married_2children", "income_key": "wages", "case": {"region": "VS", "married": True, "children": [6, 10]}},
    ],
    "range": [12000, 240000],
    "step": 12000,
    "edges": [36000, 60000, 120000],
}

INPUTS = {
    "taxDate": "2026-12-31",
    "scaleCode": "A (single) or B (married single earner)",
    "maritalStatus": "SINGLE if not married else MARRIED",
    "childNr": "len(children)",
    "grossAmount": "wages / 12 (monthly gross salary)",
    "realAmount": "wages / 12 (monthly actual salary)",
}


def snap(x):
    return int(round(x / 12.0)) * 12


def run(case):
    annual = int(round(case.get("wages", 0) or case.get("pension", 0)))
    monthly = int(round(annual / 12.0))
    married = bool(case.get("married", False))
    child_nr = len(case.get("children", []))
    status = "MARRIED" if married else "SINGLE"
    scale = "B" if married else "A"

    params = {
        "taxDate": "2026-12-31",
        "scaleCode": scale,
        "maritalStatus": status,
        "childNr": str(child_nr),
        "grossAmount": str(monthly),
        "realAmount": str(monthly),
        "trace": "false",
    }
    target_url = f"{API_URL}?{urllib.parse.urlencode(params)}"

    def get():
        st, b = fetch(target_url)
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d = json.loads(b)
        tot_monthly = float(d["total"])
        return {"1100": round(tot_monthly * 12.0, 2)}

    return cached(ID, params, get, parse)
