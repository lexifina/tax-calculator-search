"""Switzerland: Canton Ticino Imposta sugli utili immobiliari (ISUI).
URL: https://www4.ti.ch/dfe/dc/sportello/calcolatori-dimposta/isui
case_kind: transfer (OECD 4400).
Calculates cantonal real estate capital gains tax on real property transfers.
"""
import os, sys, re, html, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_tiisui"
URL = "https://www4.ti.ch/dfe/dc/sportello/calcolatori-dimposta/isui"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Ticino Imposta sugli utili immobiliari (ISUI)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "case_kind": "transfer",
    "currency": "CHF",
    "headings": {
        "4400": "Imposta dovuta",
    },
    "families": [
        {
            "name": "isui_5yr",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "region": "TI",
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
    "anno": "2026",
    "prezzoVendita": "price (sale price / gain)",
    "prezzoAcquisto": "0 (acquisition price)",
    "costiRistrutturazione": "0",
    "costiAltri": "0",
    "anni": "5 (holding period: 5 years)",
    "mesi": "0",
    "giorni": "0",
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get("price", 0))
    post_data = {
        "anno": "2026",
        "prezzoVendita": str(price),
        "prezzoAcquisto": "0",
        "costiRistrutturazione": "0",
        "costiAltri": "0",
        "anni": "5",
        "mesi": "0",
        "giorni": "0",
    }
    body = urllib.parse.urlencode(post_data).encode("utf-8")
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    def get():
        st, b = fetch(URL, method="POST", data=body, headers=headers)
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        text = b.decode("utf-8", errors="replace")
        m = re.search(r'id="impostaDovuta"[^>]*value="([^"]*)"', text)
        if not m:
            raise FetchError("impostaDovuta not found in response")
        val_str = html.unescape(m.group(1)).replace("'", "").replace(" ", "").replace("\xa0", "").strip()
        try:
            val = float(val_str)
        except ValueError:
            raise FetchError(f"Could not parse numeric value: {val_str}")
        return {"4400": val}

    return cached(ID, {"post": post_data}, get, parse)
