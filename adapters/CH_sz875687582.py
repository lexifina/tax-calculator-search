"""Switzerland: Canton of Schwyz tax calculator (Steuerrechner Einkommen und Vermögen – Kanton Schwyz).
Kind json-api (POST json to api.etax.ch/api/v2/np/income?template=sz with token from /api/v2/token/notrack).
Computes cantonal, municipal (Schwyz BFS 1372 / community ID 1115), and direct federal income tax.
Heading 1100 = total_tax.total."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "CH_sz875687582"
URL = "https://www.sz.ch/finanzdepartement/steuerverwaltung/privatpersonen/steuerrechnung/steuerkalkulator-natuerliche-personen.html/8756-8758-8802-10332-10354-13197-13430-10412"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "Canton of Schwyz, communal (Schwyz BFS 1372), and direct federal income tax",
    "tax_year": "2025",
    "kind": "json-api",
    "model_year": 2025,
    "currency": "CHF",
    "headings": {"1100": "total_tax.total"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "married_2_children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [6, 11]}},
    ],
    "range": [10000, 300000],
    "step": 100,
    "edges": [],
    "law_urls": [
        "https://www.sz.ch/finanzdepartement/steuerverwaltung/privatpersonen/steuerrechnung/steuerkalkulator-natuerliche-personen.html/8756-8758-8802-10332-10354-13197-13430-10412"
    ],
    "law_keywords": ["Einkommenssteuer", "Kanton Schwyz", "Gemeindesteuer", "Bundessteuer"],
}

INPUTS = {
    "taxable_amounts.cantonal_income": "wages (cantonal taxable income)",
    "taxable_amounts.federal_income": "wages (federal taxable income)",
    "marital_status": "married if married else single",
    "children": "len(children)",
    "tax_community": "1115 (Schwyz / BFS 1372)",
    "religion": "other_none (no church tax)",
    "partner_religion": "other_none (no church tax)",
    "tax_year": "2025",
}


def snap(x):
    return int(round(x / 100.0)) * 100


_TOKEN = None
_TOKEN_EXP = 0.0


def _get_token():
    global _TOKEN, _TOKEN_EXP
    now = time.time()
    if _TOKEN and now < _TOKEN_EXP - 60:
        return _TOKEN
    token_url = "https://api.etax.ch/api/v2/token/notrack"
    token_body = {"sid": "54c77437-b99f-4325-b46e-6ac07e63840f", "referer": ""}
    st, tb = fetch(token_url, method="POST", data=token_body, headers={
        "Content-Type": "application/json",
        "Referer": "https://calc.etax.ch/",
    })
    if st != 200:
        raise FetchError(f"Token HTTP {st}")
    d = json.loads(tb)
    _TOKEN = d["token"]
    _TOKEN_EXP = now + 3500
    return _TOKEN


def run(case):
    amt = int(round(case["wages"]))
    children = case.get("children") or []
    n_children = len(children) if isinstance(children, (list, tuple)) else int(children)
    married = bool(case.get("married"))

    body = {
        "basic_data": {
            "children": n_children,
            "domicile": None,
            "marital_status": "married" if married else "single",
            "partner_religion": "other_none",
            "religion": "other_none",
            "tax_community": 1115,  # Schwyz (BFS 1372)
            "church_tax_community": 0,
            "partner_church_tax_community": 0,
            "tax_year": int(META["tax_year"]),
            "religions_person_count": {"ev_ref": 0, "rom_cath": 0, "other_none": 2 if married else 1},
            "birthdate": "1990-01-01",
            "partner_birthdate": "1990-01-01",
        },
        "fiscal_factors": {
            "taxable_amounts": {"cantonal_income": amt, "cantonal_wealth": 0, "federal_income": amt},
            "tax_determinating_income_and_wealth": {"cantonal_income": amt, "cantonal_wealth": 0, "federal_income": amt},
            "qualified_participation": {
                "private_assets": {"cantonal_income": 0, "cantonal_wealth": 0, "federal_income": 0},
                "commercial_assets": {"cantonal_income": 0, "cantonal_wealth": 0, "federal_income": 0},
            },
            "other_securities": {"cantonal_income": 0, "cantonal_wealth": 0, "federal_income": 0},
        },
        "exclusions": ["personal_tax"],
    }

    def get():
        token = _get_token()
        calc_url = "https://api.etax.ch/api/v2/np/income?template=sz"
        st, b = fetch(calc_url, method="POST", data=body, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "Referer": "https://calc.etax.ch/",
        })
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d = json.loads(b)
        tot = d.get("total_tax", {}).get("total")
        if tot is None:
            raise FetchError("total_tax.total missing")
        return {"1100": float(tot)}

    return cached(ID, body, get, parse)
