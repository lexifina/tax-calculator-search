"""Kanton Luzern (CH): liquidation profit tax on business cessation (Liquidationsgewinnsteuern).
Kind html-form (ASP.NET form POST).
Computes cantonal, communal (Luzern), and direct federal tax on liquidation profit (Geschäftsaufgabe).
OECD heading: 1100 (Gesamte Liquidationssteuer: Kanton, Gemeinde, Bund)."""
import os, sys, re, urllib.parse, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_steuernliquidatio"
URL = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_natuerliche_personen/liquidationsgewinnsteuern"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "Kanton Luzern liquidation profit tax on business cessation (Liquidationsgewinnsteuern)",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {"1100": "Gesamte Liquidationssteuer (Kanton, Gemeinde, Bund)"},
    "families": [
        {"name": "single", "income_key": "selfEmployment", "case": {"region": "LU", "married": False, "children": []}},
        {"name": "married", "income_key": "selfEmployment", "case": {"region": "LU", "married": True, "children": []}},
        {"name": "single_with_children", "income_key": "selfEmployment", "case": {"region": "LU", "married": False, "children": [8]}},
    ],
    "range": [10000, 500000],
    "step": 10000,
    "edges": [20000, 50000, 100000, 200000],
}

INPUTS = {
    "maincontent_2$txtLiquidationsgewinn": "selfEmployment or wages (liquidation profit / Liquidationsgewinn)",
    "maincontent_2$ddlTarif": "1 if single, 2 if single with children, 4 if married",
    "maincontent_2$ddlGemeinde": "Luzern",
    "maincontent_2$ddlKonfession": "4 (Andere / keine)",
    "maincontent_2$ddlJahr": "25 (2026)",
    "maincontent_2$txtFiktiverEinkauf": "0 (fictitious pension buy-in)",
}

_TOKENS = None


def _get_tokens():
    global _TOKENS
    if _TOKENS is not None:
        return _TOKENS
    page_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID, "page.html")
    if os.path.exists(page_path):
        with open(page_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        st, b = fetch(URL)
        if st != 200:
            raise FetchError(f"HTTP {st} fetching page for tokens")
        text = b.decode("utf-8", errors="replace")
    vs = re.search(r"id=[\"\']__VIEWSTATE[\"\']\s+value=[\"\']([^\'\"]*)[\"\']", text)
    vsg = re.search(r"id=[\"\']__VIEWSTATEGENERATOR[\"\']\s+value=[\"\']([^\'\"]*)[\"\']", text)
    ev = re.search(r"id=[\"\']__EVENTVALIDATION[\"\']\s+value=[\"\']([^\'\"]*)[\"\']", text)
    if not (vs and vsg and ev):
        raise FetchError("ASP.NET form tokens not found in page")
    _TOKENS = (vs.group(1), vsg.group(1), ev.group(1))
    return _TOKENS


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    amt = int(round(case.get("selfEmployment", case.get("wages", 0))))
    if amt < 0:
        amt = 0
    married = bool(case.get("married", False))
    children = list(case.get("children", []))

    if married:
        tarif = "4"
    elif children:
        tarif = "2"
    else:
        tarif = "1"

    vs, vsg, ev = _get_tokens()

    data = {
        "__EVENTTARGET": "",
        "__EVENTARGUMENT": "",
        "__LASTFOCUS": "",
        "__VIEWSTATE": vs,
        "__VIEWSTATEGENERATOR": vsg,
        "__EVENTVALIDATION": ev,
        "maincontent_2$ddlGemeinde": "Luzern",
        "maincontent_2$ddlJahr": "25",  # 2026
        "maincontent_2$txtFiktiverEinkauf": "0",
        "maincontent_2$txtLiquidationsgewinn": str(amt),
        "maincontent_2$ddlTarif": tarif,
        "maincontent_2$ddlKonfession": "4",
        "maincontent_2$txtName2": "",
        "maincontent_2$btnSubmit": "berechnen",
    }

    key = {
        "amt": amt,
        "tarif": tarif,
        "gemeinde": "Luzern",
        "jahr": "2026",
    }

    body_bytes = urllib.parse.urlencode(data).encode("utf-8")

    def get():
        st, b = fetch(URL, method="POST", data=body_bytes, headers={"Content-Type": "application/x-www-form-urlencoded"})
        if st != 200:
            raise FetchError(f"HTTP {st} on form POST")
        return b

    def parse(b):
        text = b.decode("utf-8", errors="replace")
        m = re.search(r"name=[\"\']maincontent_2\$txtTotal[\"\'][^>]*value=[\"\']([^\"\']*)[\"\']", text)
        if not m:
            m = re.search(r"id=[\"\']maincontent_2_txtTotal[\"\'][^>]*value=[\"\']([^\"\']*)[\"\']", text)
        if not m:
            raise FetchError("Total Liquidationssteuer not found in response")
        val_str = html.unescape(m.group(1)).replace("’", "").replace("'", "").strip()
        val = float(val_str)
        return {"1100": val}

    return cached(ID, key, get, parse)
