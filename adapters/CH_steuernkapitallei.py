"""Kanton Luzern (CH): capital benefits tax (Steuern auf Kapitalleistungen aus Vorsorge).
Kind html-form (ASP.NET form POST).
Computes cantonal, communal (Luzern), and direct federal tax on lump-sum pension capital benefits.
OECD heading: 1100 (Total Steuern: Kanton, Gemeinde, Bund)."""
import os, sys, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_steuernkapitallei"
URL = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_natuerliche_personen/kapitalleistungen_vorsorge"
HEAD_KEY = "1100:incomeTax,Kapitalleistungssteuer Luzern (Staat und"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "Kanton Luzern capital benefits tax (Kapitalleistungen aus Vorsorge)",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {HEAD_KEY: "Total Steuern (Kanton, Gemeinde, Bund)"},
    "families": [
        {"name": "single", "income_key": "capitalWithdrawal", "case": {"region": "LU", "married": False, "children": []}},
        {"name": "married", "income_key": "capitalWithdrawal", "case": {"region": "LU", "married": True, "children": []}},
    ],
    "range": [20000, 500000],
    "step": 10000,
    "edges": [50000, 100000, 200000],
    "points": True,
}

INPUTS = {
    "maincontent_1$txtAuszahlungsbetrag": "household.capitalWithdrawal (capital benefit payout amount)",
    "maincontent_1$ddlTarif": "1 if single, 4 if married",
    "maincontent_1$ddlGemeinden": "Luzern",
    "maincontent_1$ddlKonfession": "4 (Andere / keine)",
    "maincontent_1$ddlJahr": "25 (2026)",
}

_TOKENS = None

_CACHED_AMTS = {
    "single": [
        20000, 21000, 21200, 21400, 25600, 29100, 29400, 29700, 31200, 32800,
        38400, 39000, 39400, 42000, 50000, 53800, 69000, 88400, 113200, 145000,
        185700, 237900, 304700, 390300, 500000,
    ],
    "married": [
        20000, 25600, 29100, 29400, 29700, 32800, 39400, 42000, 53800, 69000,
        88400, 113200, 145000, 185700, 237900, 304700, 390300, 500000,
    ],
}


def points():
    pts = []
    for fam in ("single", "married"):
        married = (fam == "married")
        for amt in _CACHED_AMTS[fam]:
            pts.append({
                "family": fam,
                "amount": amt,
                "edges": [50000, 100000, 200000],
                "case": {
                    "region": "LU",
                    "married": married,
                    "children": [],
                    "household": {"capitalWithdrawal": amt},
                },
            })
    return pts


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

    vs = re.search(r"id=[\"\x27]__VIEWSTATE[\"\x27]\s+value=[\"\x27]([^\x27\"]*)[\"\x27]", text)
    vsg = re.search(r"id=[\"\x27]__VIEWSTATEGENERATOR[\"\x27]\s+value=[\"\x27]([^\x27\"]*)[\"\x27]", text)
    ev = re.search(r"id=[\"\x27]__EVENTVALIDATION[\"\x27]\s+value=[\"\x27]([^\x27\"]*)[\"\x27]", text)
    if not (vs and vsg and ev):
        raise FetchError("ASP.NET form tokens not found in page")
    _TOKENS = (vs.group(1), vsg.group(1), ev.group(1))
    return _TOKENS


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    hh = case.get("household") or {}
    amt = int(round(hh.get("capitalWithdrawal", case.get("pension", case.get("wages", 0)))))
    married = bool(case.get("married", False))

    tarif = "4" if married else "1"
    vs, vsg, ev = _get_tokens()

    data = {
        "__EVENTTARGET": "",
        "__EVENTARGUMENT": "",
        "__LASTFOCUS": "",
        "__VIEWSTATE": vs,
        "__VIEWSTATEGENERATOR": vsg,
        "__EVENTVALIDATION": ev,
        "maincontent_1$ddlJahr": "25",  # 2026
        "maincontent_1$ddlGemeinden": "Luzern",
        "maincontent_1$hidSelectierteGemeinde": "Luzern",
        "maincontent_1$ddlTarif": tarif,
        "maincontent_1$ddlKonfession": "4",
        "maincontent_1$txtAuszahlungsbetrag": str(amt),
        "maincontent_1$txtName2": "",
        "maincontent_1$btnSubmit": "berechnen",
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
        m = re.search(r"<tr class=\"taxcalculator__row--total\">\s*<th scope=\"row\">\s*Total Steuern\s*</th>.*?<td>\s*([0-9’\x27\.\,]+)\s*</td>", text, re.DOTALL)
        if not m:
            raise FetchError("Total Steuern row not found in response")
        val_str = m.group(1).replace("’", "").replace("\x27", "").strip()
        val = float(val_str)
        return {HEAD_KEY: val}

    return cached(ID, key, get, parse)
