"""Switzerland (Canton Schwyz): Corporate Income and Capital Tax Calculator for Kapitalgesellschaften (AG, GmbH).
URL: https://www.sz.ch/finanzdepartement/steuerverwaltung/unternehmen/steuerrechnung/steuerkalkulator-juristische-personen.html/8756-8758-8802-10332-10354-13198-13200-13435
Kind: json-api (POST to api.etax.ch/api/v2/jp/profit?template=sz with token from /api/v2/token/notrack).
Computes corporate income tax (OECD 1200: Cantonal/communal Gewinnsteuer + Direkte Bundessteuer)
and capital tax (OECD 4200: Cantonal/communal Kapitalsteuer).
"""
import os, sys, json, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_sz875687583"
URL = "https://www.sz.ch/finanzdepartement/steuerverwaltung/unternehmen/steuerrechnung/steuerkalkulator-juristische-personen.html/8756-8758-8802-10332-10354-13198-13200-13435"

META = {
    "id": ID,
    "country": "CH",
    "tax": "corporate income and capital tax",
    "name": "Canton Schwyz Corporate Tax Calculator",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "json-api",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gewinnsteuer (Kanton, Gemeinde und Bund)",
        "4200": "Kapitalsteuer (Kanton und Gemeinde)",
    },
    "families": [
        {
            "name": "company_capital_0",
            "income_key": "profit",
            "case": {"kind": "company", "capital": 0},
            "range": [10000, 1000000],
        },
        {
            "name": "company_capital_500k",
            "income_key": "profit",
            "case": {"kind": "company", "capital": 500000},
            "range": [10000, 1000000],
        },
    ],
    "range": [10000, 1000000],
    "step": 10000,
    "edges": [10000, 50000, 100000, 250000, 500000, 1000000],
    "law_urls": [URL],
    "law_keywords": ["Gewinnsteuer", "Kapitalsteuer", "Kanton Schwyz", "Kapitalgesellschaft"],
}

INPUTS = {
    "fiscal_factors.taxable_amounts.cantonal_profit": "profit (CHF)",
    "fiscal_factors.taxable_amounts.federal_profit": "profit (CHF)",
    "fiscal_factors.taxable_amounts.cantonal_capital": "capital (CHF, default 0)",
    "basic_data.tax_year": "2025",
    "basic_data.tax_community": "1115 (Schwyz)",
    "basic_data.company_type": "ordinary",
    "basic_data.legal_form": "limited",
}


def snap(x):
    return max(0, int(round(x)))


_TOKEN = None
_TOKEN_EXP = 0.0


def _get_token():
    global _TOKEN, _TOKEN_EXP
    now = time.time()
    if _TOKEN and now < _TOKEN_EXP - 60:
        return _TOKEN
    token_url = "https://api.etax.ch/api/v2/token/notrack"
    token_body = {"sid": "54c77437-b99f-4325-b46e-6ac07e63840f", "referer": ""}
    st, tb = fetch(
        token_url,
        method="POST",
        data=token_body,
        headers={
            "Content-Type": "application/json",
            "Referer": "https://calc.etax.ch/",
        },
    )
    if st != 200:
        raise FetchError(f"Token HTTP {st}")
    d = json.loads(tb)
    _TOKEN = d["token"]
    _TOKEN_EXP = now + 3500
    return _TOKEN


def run(case):
    profit = snap(case.get("profit", 0))
    capital = snap(case.get("capital", 0))

    body = {
        "basic_data": {
            "domicile": None,
            "tax_community": 1115,  # Schwyz (BFS 1372)
            "tax_year": int(META["tax_year"]),
            "company_type": "ordinary",
            "legal_form": "limited",
            "calculation_model": "before_tax",
        },
        "fiscal_factors": {
            "taxable_amounts": {
                "cantonal_profit": profit,
                "cantonal_capital": capital,
                "federal_profit": profit,
            },
            "tax_determinating_amounts": {
                "cantonal_profit": profit,
                "cantonal_capital": capital,
                "federal_profit": profit,
            },
            "deduction_for_participations": {
                "cantonal_profit": 0,
                "cantonal_capital": 0,
                "federal_profit": 0,
            },
            "license_income": 0,
            "dividend": 0,
        },
    }

    def get():
        token = _get_token()
        calc_url = "https://api.etax.ch/api/v2/jp/profit?template=sz"
        st, b = fetch(
            calc_url,
            method="POST",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
                "Referer": "https://calc.etax.ch/",
            },
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d = json.loads(b)
        tot_profit = d.get("total_tax", {}).get("profit")
        tot_cap = d.get("total_tax", {}).get("capital")
        if tot_profit is None:
            raise FetchError("total_tax.profit missing")
        return {
            "1200": float(tot_profit),
            "4200": float(tot_cap if tot_cap is not None else 0.0),
        }

    return cached(ID, body, get, parse, ext="json")
