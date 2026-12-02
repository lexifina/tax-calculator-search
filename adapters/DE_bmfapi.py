"""Germany: BMF Programmablaufplan external XML interface (Lohnsteuer + Solidaritätszuschlag 2026). Kind json-api (XML GET).
Uses https://www.bmf-steuerrechner.de/interface/2026Version1.xhtml?code=LSt2026ext (published by BMF for automated QA)."""
import os, sys, xml.etree.ElementTree as ET
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "DE_bmfapi"
URL = "https://www.bmf-steuerrechner.de/interface/einganginterface.xhtml"
ENDPOINT = "https://www.bmf-steuerrechner.de/interface/2026Version1.xhtml"
CODE = "LSt2026ext"
KVZ_2026 = "2.90"   # BMG published 2026 average statutory health Zusatzbeitrag (2.9%)

META = {
    "id": ID,
    "country": "DE",
    "tax": "BMF Programmablaufplan external XML interface (Lohnsteuer + Solidaritätszuschlag 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "json-api",
    "currency": "EUR",
    "headings": {"1100": "(LSTLZZ + SOLZLZZ) / 100"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "married_1earner", "income_key": "wages",
         "case": {"age": 40, "married": True, "spouse": {"wages": 0, "age": 40}}},
        {"name": "single_parent_1child", "income_key": "wages",
         "case": {"age": 40, "children": [8]}},
    ],
    "range": [12000, 400000],
    "step": 1,
    "edges": [16500, 69750, 101400, 115000, 290000],
    "law_urls": ["https://www.gesetze-im-internet.de/estg/__32a.html",
                 "https://www.gesetze-im-internet.de/estg/__39b.html"],
    "law_keywords": ["Lohnsteuer", "Programmablaufplan", "Solidaritätszuschlag", "Vorsorgepauschale"],
}

INPUTS = {
    "RE4 (Cent)": "wages * 100 (annual gross salary in Euro-Cent)",
    "LZZ": "1 (annual / Jahr, fixed)",
    "STKL": "3 if married (1-earner), 2 if unmarried with children, else 1",
    "PVZ": "0 if children else 1 (childless care-insurance surcharge, age >= 23)",
    "ZKF": "len(children) (Kinderfreibeträge for SolZ)",
    "KRV": "0 (statutory pension insured, fixed)",
    "KVZ": "2.90 (2026 published average statutory KV Zusatzbeitrag %)",
}


def snap(x):
    return int(round(x))


def run(case):
    wages = int(round(case["wages"]))
    married = bool(case.get("married", False))
    kids = len(case.get("children") or [])
    stkl = 3 if married else (2 if kids > 0 else 1)
    pvz = 0 if kids > 0 else 1
    params = {
        "code": CODE,
        "LZZ": "1",
        "RE4": str(wages * 100),
        "STKL": str(stkl),
        "KRV": "0",
        "KVZ": KVZ_2026,
        "PVZ": str(pvz),
    }
    if kids > 0:
        params["ZKF"] = str(kids)
    key = {"endpoint": ENDPOINT, "params": params}
    url = ENDPOINT + "?" + urlencode(params)

    def get():
        st, b = fetch(url)
        if st != 200:
            raise FetchError("HTTP %s" % st)
        return b

    def parse(b):
        root = ET.fromstring(b)
        aus = {}
        for el in root.findall(".//ausgabe"):
            aus[el.attrib["name"]] = int(el.attrib["value"]) / 100.0
        if "LSTLZZ" not in aus:
            raise FetchError("unexpected XML: %s" % b[:160])
        return {"1100": round(aus["LSTLZZ"] + aus.get("SOLZLZZ", 0.0), 2)}

    return cached(ID, key, get, parse)
