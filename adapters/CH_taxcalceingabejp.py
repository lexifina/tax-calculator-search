"""Switzerland (Canton Appenzell Innerrhoden): Corporate Income Tax (Kapitalgesellschaften).
URL: https://taxcalc.ai.ch/jp/EingabeJP.php
Results URL: https://taxcalc.ai.ch/jp/AusgabeJP.php
case_kind: company (OECD 1200).
Calculates corporate income tax (cantonal, district, communal, and direct federal tax)
for legal entities (Kapitalgesellschaften) in Canton Appenzell Innerrhoden.
"""
import os, re, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_taxcalceingabejp"
URL = "https://taxcalc.ai.ch/jp/EingabeJP.php"
CALC_URL = "https://taxcalc.ai.ch/jp/AusgabeJP.php"

META = {
    "id": ID,
    "country": "CH",
    "tax": "corporate income tax (Kapitalgesellschaften AI)",
    "name": "Appenzell Innerrhoden Corporate Tax Calculator",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gesamte Steuerbelastung (Kanton, Bezirk, Gemeinde und Bund), CHF",
    },
    "families": [
        {
            "name": "company_profit",
            "income_key": "profit",
            "case": {
                "kind": "company",
                "capital": 0,
            },
            "range": [10000, 1000000],
        },
        {
            "name": "company_profit_cap100k",
            "income_key": "profit",
            "case": {
                "kind": "company",
                "capital": 100000,
            },
            "range": [10000, 1000000],
        },
    ],
    "range": [10000, 1000000],
    "step": 50000,
    "edges": [0, 10000, 50000, 100000, 250000, 500000, 1000000],
    "law_urls": [URL],
    "law_keywords": ["Steuergesetz", "Appenzell Innerrhoden", "Gewinnsteuer", "Kapitalgesellschaft"],
}

INPUTS = {
    "stbRG": "profit (taxable net profit canton/commune, CHF)",
    "dbststbRG": "profit (taxable net profit federal direct tax, CHF)",
    "stbVM": "capital (taxable equity / closing capital, CHF)",
    "stbDividende": "taxable dividend (0)",
    "BetAbzStaat": "participation deduction canton (0)",
    "BetAbzBund": "participation deduction federal (0)",
    "Jahr": "tax_year (2026)",
    "GesArt_code": "1 (Kapitalgesellschaft)",
}


def snap(x):
    return int(round(x))


def run(case):
    profit = max(0, snap(case.get("profit", 0)))
    capital = max(0, snap(case.get("capital", 0)))

    params = {
        "stbRG": profit,
        "stbDividende": 0,
        "stbVM": capital,
        "dbststbRG": profit,
        "BetAbzStaat": 0,
        "BetAbzBund": 0,
        "Jahr": 2026,
        "GesArt_code": 1,
    }
    query_str = urllib.parse.urlencode(params)
    target_url = f"{CALC_URL}?{query_str}"

    def get():
        status, body = fetch(target_url, "GET")
        if status != 200:
            raise FetchError(f"HTTP {status} fetching {target_url}")
        return body

    def parse(body):
        text = body.decode("utf-8", errors="replace")
        m = re.search(
            r'Gesamte\s+Steuerbelastung.*?</font></strong></div></td>\s*<td><div[^>]*><strong><font[^>]*>([0-9\',.]+)</font>',
            text,
            re.DOTALL,
        )
        if not m:
            m = re.search(r'Gesamte\s+Steuerbelastung.*?([0-9\',]+\.[0-9]{2})', text, re.DOTALL)
        if not m:
            raise FetchError("Failed to parse Gesamte Steuerbelastung from calculator response")
        val_str = m.group(1).replace("'", "").replace(",", "")
        total_tax = float(val_str)
        return {"1200": total_tax}

    return cached(ID, {"params": params}, get, parse, ext="html")
