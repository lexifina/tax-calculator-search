"""Switzerland: Canton Appenzell Innerrhoden Grundstückgewinnsteuer (GGSt).
URL: https://taxcalc.ai.ch/ggst/EingabeGGSt.php
case_kind: transfer (OECD 4400).
Calculates cantonal real estate capital gains tax on the transfer/alienation of real property.
"""
import os, sys, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_taxcalceingabeggs"
URL = "https://taxcalc.ai.ch/ggst/EingabeGGSt.php"
CALC_URL = "https://taxcalc.ai.ch/ggst/AusgabeGGSt.php"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Appenzell Innerrhoden Grundstückgewinnsteuer (GGSt)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "case_kind": "transfer",
    "currency": "CHF",
    "headings": {
        "4400": "Steuerbetrag Grundstückgewinnsteuer, CHF",
    },
    "families": [
        {
            "name": "ggst_5yr",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "region": "AI",
                "buyer": "individual",
                "asset_kind": "home",
            },
            "range": [10000, 500000],
        },
    ],
    "range": [10000, 500000],
    "step": 20000,
}

INPUTS = {
    "EigdaDauer": "5 (holding period: 5 years)",
    "EigdaEinheit": "365 (unit: years)",
    "SteGGStGrdGew": "price (taxable capital gain)",
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get("price", 0))
    params = {
        "EigdaDauer": "5",
        "EigdaEinheit": "365",
        "SteGGStGrdGew": str(price),
    }
    url = CALC_URL + "?" + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(url, method="GET")
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        text = b.decode("utf-8", errors="replace")
        lines = [re.sub(r"<[^>]+>", " ", l).strip() for l in text.splitlines()]
        lines = [" ".join(l.split()) for l in lines if l]
        val = None
        for i, l in enumerate(lines):
            if "Steuerbetrag" in l:
                m = re.search(r"Steuerbetrag\s+([0-9\',.]+)", l)
                if m:
                    val = float(m.group(1).replace("'", ""))
                elif i + 1 < len(lines):
                    m2 = re.search(r"([0-9\',.]+)", lines[i + 1])
                    if m2:
                        val = float(m2.group(1).replace("'", ""))
        if val is None:
            raise FetchError("Steuerbetrag not found in response")
        return {"4400": val}

    return cached(ID, {"params": params}, get, parse)
