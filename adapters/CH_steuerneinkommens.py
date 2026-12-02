"""Kanton Luzern (CH): income tax calculator for individuals (steuern.lu.ch).
Kind html-form (ASP.NET form POST).
Computes cantonal, communal (Luzern), personal, and direct federal income tax on taxable income.
OECD heading: 1100 (total income tax)."""
import os, sys, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_steuerneinkommens"
URL = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_natuerliche_personen/EinkommensVermoegenssteuern"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "Kanton Luzern cantonal, communal, and direct federal income tax",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {"1100": "Total Steuern (Kanton, Gemeinde, Bund)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"region": "LU", "married": False, "children": []}},
        {"name": "married", "income_key": "wages", "case": {"region": "LU", "married": True, "children": []}},
        {"name": "married_2_children", "income_key": "wages", "case": {"region": "LU", "married": True, "children": [6, 11]}},
    ],
    "range": [10000, 300000],
    "step": 5000,
    "edges": [14000, 20000, 50000, 100000],
}

INPUTS = {
    "maincontent_0$txtEinkommenKanton": "wages (cantonal taxable income)",
    "maincontent_0$txtEinkommenBund": "wages (direct federal taxable income)",
    "maincontent_0$txtVermoegenKanton": "0 (wealth)",
    "maincontent_0$ddlTarif": "1 if single, 2 if single with children, 4 if married",
    "maincontent_0$ddlKinder": "number of children",
    "maincontent_0$ddlGemeinden": "Luzern",
    "maincontent_0$ddlKonfession": "4 (Andere / keine)",
    "maincontent_0$ddlJahr": "25 (2026)",
}

# Cached tokens from saved page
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
            raise FetchError(f"HTTP {st} on GET tokens")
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
    amt = int(round(case.get("wages", 0)))
    married = bool(case.get("married", False))
    raw_ch = case.get("children", 0)
    children = len(raw_ch) if isinstance(raw_ch, list) else int(raw_ch or 0)

    if married:
        tarif = "4"
    elif children > 0:
        tarif = "2"
    else:
        tarif = "1"

    kinder = str(min(children, 9))

    vs, vsg, ev = _get_tokens()

    data = {
        "__EVENTTARGET": "",
        "__EVENTARGUMENT": "",
        "__LASTFOCUS": "",
        "__VIEWSTATE": vs,
        "__VIEWSTATEGENERATOR": vsg,
        "__EVENTVALIDATION": ev,
        "maincontent_0$ddlJahr": "25",  # 2026
        "maincontent_0$ddlGemeinden": "Luzern",
        "maincontent_0$hidSelectierteGemeinde": "Luzern",
        "maincontent_0$ddlTarif": tarif,
        "maincontent_0$ddlKinder": kinder,
        "maincontent_0$ddlKonfession": "4",
        "maincontent_0$txtEinkommenKanton": str(amt),
        "maincontent_0$txtVermoegenKanton": "0",
        "maincontent_0$txtEinkommenBund": str(amt),
        "maincontent_0$txtAbweichendesEinkommenKanton": "",
        "maincontent_0$txtAbweichendesVermoegenKanton": "",
        "maincontent_0$txtAbweichendesEinkommenBund": "",
        "maincontent_0$txtName2": "",
        "maincontent_0$btnSubmit": "berechnen",
    }

    key = {
        "amt": amt,
        "tarif": tarif,
        "kinder": kinder,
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
        m = re.search(r"<tr class=\"taxcalculator__row--total\">\s*<th scope=\"row\">\s*Total Steuern\s*</th>.*?<td>\s*([0-9’\x27\.\,]+)\s*</td>", text, re.DOTALL)
        if not m:
            raise FetchError("Total Steuern row not found in response")
        val_str = m.group(1).replace("’", "").replace("'", "").strip()
        val = float(val_str)
        return {"1100": val}

    return cached(ID, key, get, parse)
