"""Switzerland (Valais / VS): Online ordinary tax calculator (taxcalculator.apps.vs.ch/home/ordinary).
REST endpoint at /svc/api/v1/calculate/ordinary. Kind json-api.
Computes cantonal, communal (Sion, 125) and direct federal income tax for natural persons.
Heading: 1100 (total personal income tax: canton + commune + federation)."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_taxcalculaordinary"
URL = "https://taxcalculator.apps.vs.ch/home/ordinary"
API_URL = "https://taxcalculator.apps.vs.ch/svc/api/v1/calculate/ordinary"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Valais cantonal, communal and direct federal income tax (Sion)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "json-api",
    "currency": "CHF",
    "headings": {"1100": "Total Steuern (Kanton, Gemeinde, Bund)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"region": "VS", "married": False, "children": []}},
        {"name": "married_2_children", "income_key": "wages", "case": {"region": "VS", "married": True, "children": [6, 11]}},
    ],
    "range": [10000, 300000],
    "step": 5000,
    "edges": [],
    "law_urls": ["https://lex.vs.ch/frontend/versions/3151"],
    "law_keywords": ["Steuergesetz", "Revenu imposable", "Valais"],
}

INPUTS = {
    "taxDate": "tax_year (2026-12-31)",
    "maritalStatus": "SINGLE if not married else MARRIED",
    "municipalityNr": "125 (Sion)",
    "childNr": "len(children)",
    "revenueCanton": "wages (taxable income)",
    "revenueMunicipality": "wages (taxable income)",
    "revenueCountry": "wages (taxable income)",
    "capital*": "0 (wealth)",
}


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    amt = int(round(case.get("wages", 0) or case.get("pension", 0)))
    married = bool(case.get("married", False))
    child_nr = len(case.get("children", []))
    status = "MARRIED" if married else "SINGLE"

    params = {
        "taxDate": "2026-12-31",
        "maritalStatus": status,
        "municipalityNr": "125",
        "childNr": str(child_nr),
        "revenueCanton": str(amt),
        "revenueDetCanton": str(amt),
        "revenueMunicipality": str(amt),
        "revenueDetMunicipality": str(amt),
        "revenueCountry": str(amt),
        "revenueDetCountry": str(amt),
        "capitalCanton": "0",
        "capitalDetCanton": "0",
        "capitalMunicipality": "0",
        "capitalDetMunicipality": "0",
    }
    query_str = urllib.parse.urlencode(params)
    target_url = f"{API_URL}?{query_str}"

    def get():
        st, b = fetch(target_url)
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d = json.loads(b)
        tot = float(d["total"])
        return {"1100": tot}

    return cached(ID, params, get, parse)
