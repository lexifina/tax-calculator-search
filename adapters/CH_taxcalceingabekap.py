"""Appenzell Innerrhoden (CH): capital benefits tax calculator (taxcalc.ai.ch/KapAbf/EingabeKapAbf.php).
Kind html-form.
Submits to AusgabeKapAbf.php to compute cantonal, district/municipal, and direct federal tax on lump-sum pension capital benefits (Kapitalabfindung).
OECD heading: 1100 (total income tax: cantonal, communal, direct federal)."""
import os, sys, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_taxcalceingabekap"
URL = "https://taxcalc.ai.ch/KapAbf/EingabeKapAbf.php"
API_URL = "https://taxcalc.ai.ch/KapAbf/AusgabeKapAbf.php"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "Appenzell Innerrhoden capital benefits tax (Kapitalabfindung)",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {"1100": "Gesamte Steuerbelastung (CHF)"},
    "families": [
        {"name": "single", "income_key": "pension", "case": {"region": "AI", "married": False, "children": []}},
        {"name": "married", "income_key": "pension", "case": {"region": "AI", "married": True, "children": []}},
    ],
    "range": [20000, 500000],
    "step": 10000,
    "edges": [50000, 100000, 200000],
}

INPUTS = {
    "stbEK": "pension (cantonal taxable capital benefit)",
    "dbststbEK": "pension (direct federal taxable capital benefit)",
    "Ziv": "1 if single, 2 if married",
    "Bzk": "2 (Appenzell)",
    "Sgm": "2 (Appenzell)",
    "Kgm": "1 (None / no church tax)",
    "KgmEF": "1 (None)",
    "Stj": "2026 (tax year)",
}


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    amt = int(round(case.get("pension", case.get("wages", 0))))
    married = bool(case.get("married", False))

    params = {
        "stbEK": str(amt),
        "dbststbEK": str(amt),
        "Stj": "2026",
        "Ziv": "2" if married else "1",
        "Bzk": "2",  # Appenzell
        "Sgm": "2",  # Appenzell
        "Kgm": "1",  # None
        "KgmEF": "1",  # None
    }
    query_str = urllib.parse.urlencode(params)
    target_url = f"{API_URL}?{query_str}"

    def get():
        st, b = fetch(target_url)
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        text = b.decode("utf-8", errors="replace")
        m = re.search(r"Gesamte\s+Steuerbelastung.*?<strong>\s*([0-9',]+\.[0-9]{2})\s*</strong>", text, re.DOTALL)
        if not m:
            m = re.search(r"Gesamte\s+Steuerbelastung.*?<div[^>]*>\s*(?:<strong>)?\s*([0-9',]+\.[0-9]{2})", text, re.DOTALL)
        if not m:
            raise FetchError("Gesamte Steuerbelastung not found in output")
        val = float(m.group(1).replace("'", "").replace(",", "").strip())
        return {"1100": val}

    return cached(ID, {"params": params}, get, parse)
