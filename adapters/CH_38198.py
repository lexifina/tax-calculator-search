"""Switzerland: ESTV Steuerrechner Juristische Personen — Gewinn- und Kapitalsteuer (Zürich 8000).
Kind: json-api (POST JSON to API_calculateManyLegalEntityTaxes).
case_kind: company (OECD 1200 Gewinnsteuer, OECD 4200 Kapitalsteuer).
Computes 2026 federal, cantonal and communal corporate profit tax (pre-tax deduction solver,
ProfitBeforeTaxes=True) and cantonal/communal capital tax for Stadt Zürich (TaxGroupID 800000000).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_38198"
URL = "https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateManyLegalEntityTaxes"
TAX_GROUP_ID = 800000000  # Stadt Zürich (BFS 261, ZH)

META = {
    "id": ID,
    "country": "CH",
    "tax": "ESTV Gewinn- und Kapitalsteuer Juristische Personen (Kanton/Stadt Zürich, pre-tax solver)",
    "name": "ESTV Steuerrechner Juristische Personen — Stadt Zürich (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://swisstaxcalculator.estv.admin.ch/#/calculator/company",
    "kind": "json-api",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gewinnsteuer (Bund + Kanton + Gemeinde + Kirche, CHF)",
        "4200": "Kapitalsteuer (Kanton + Gemeinde + Kirche + Minimalsteuer, CHF)",
    },
    "range": [10000, 1000000],
    "step": 100000,
    "families": [
        {
            "name": "zh_cap0",
            "income_key": "profit",
            "case": {"kind": "company", "region": "ZH", "capital": 0, "turnover": 1000000},
            "range": [10000, 1000000],
            "step": 100000,
            "edges": [0, 10000, 50000, 100000, 250000, 500000, 1000000],
        },
        {
            "name": "zh_cap200k",
            "income_key": "profit",
            "case": {"kind": "company", "region": "ZH", "capital": 200000, "turnover": 1000000},
            "range": [10000, 1000000],
            "step": 200000,
            "edges": [0, 50000, 100000, 250000, 500000, 1000000],
        },
        {
            "name": "zh_cap1m",
            "income_key": "profit",
            "case": {"kind": "company", "region": "ZH", "capital": 1000000, "turnover": 2000000},
            "range": [10000, 1000000],
            "step": 250000,
            "edges": [0, 50000, 100000, 500000, 1000000],
        },
    ],
    "law_urls": [
        "https://swisstaxcalculator.estv.admin.ch/",
        "https://www.fedlex.admin.ch/eli/cc/1991/1184_1184_1184/de",
    ],
    "law_keywords": ["Gewinnsteuer", "Kapitalsteuer", "DBG", "StG ZH", "Juristische Personen"],
}

INPUTS = {
    "TaxYear": "2026",
    "TaxGroupID": "800000000 (Stadt Zürich, ZH)",
    "ProfitBeforeTaxes": "true (pre-tax deduction solver: Reingewinn vor Steuern)",
    "TaxableProfitConf": "company profit (CHF)",
    "TaxableProfitCanton": "company profit (CHF)",
    "TaxableCapital": "company capital/equity (CHF)",
}


def snap(v):
    return int(round(float(v)))


def run(case):
    profit = snap(case.get("profit", 0))
    capital = snap(case.get("capital", 0))
    key_inputs = {
        "TaxYear": int(META["tax_year"]),
        "TaxGroupID": TAX_GROUP_ID,
        "ProfitBeforeTaxes": True,
        "TaxableProfit": profit,
        "TaxableCapital": capital,
    }
    payload = {
        "SimKey": None,
        "TaxYear": int(META["tax_year"]),
        "TaxGroupID": TAX_GROUP_ID,
        "ProfitBeforeTaxes": True,
        "TaxableProfitConf": profit,
        "TaxableProfitCanton": profit,
        "TaxableCapital": capital,
        "ShareCapital": capital,
        "NetProfitParticipationConf": 0,
        "NetProfitParticipationCanton": 0,
        "TotalPatentBox": 0,
        "TotalAssets": capital,
        "TotalBeneficiaryParticipation": 0,
        "TotalBenificiaryParticipation": 0,
    }

    def get():
        st, b = fetch(
            URL,
            "POST",
            payload,
            {"Content-Type": "application/json", "Accept": "application/json"},
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        data = json.loads(b.decode("utf-8"))
        rows = data.get("response") or []
        if not rows:
            raise FetchError("Empty response from ESTV API_calculateManyLegalEntityTaxes")
        r = rows[0]
        cit = (
            float(r.get("ProfitTaxFed", 0))
            + float(r.get("ProfitTaxCanton", 0))
            + float(r.get("ProfitTaxCity", 0))
            + float(r.get("ProfitTaxChurch", 0))
        )
        cap = (
            float(r.get("CapitalTaxCanton", 0))
            + float(r.get("CapitalTaxCity", 0))
            + float(r.get("CapitalTaxChurch", 0))
            + float(r.get("MinimalTaxesCanton", 0))
        )
        return {
            "1200": round(cit, 2),
            "4200": round(cap, 2),
            "_bund": float(r.get("ProfitTaxFed", 0)),
            "_kanton": float(r.get("ProfitTaxCanton", 0)),
            "_gemeinde": float(r.get("ProfitTaxCity", 0)),
            "_kirche": float(r.get("ProfitTaxChurch", 0)),
            "_cap_kanton": float(r.get("CapitalTaxCanton", 0)),
            "_cap_gemeinde": float(r.get("CapitalTaxCity", 0)),
        }

    return cached(ID, key_inputs, get, parse)
