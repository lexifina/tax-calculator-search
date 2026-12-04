"""Switzerland: Kantonales Steueramt Zuerich Steuerrechner — Direct federal income tax (Direkte Bundessteuer), 2026.
Kind json-api (POST json to webcalc.services.zh.ch/ZH-Web-Calculators/calculators/FEDERAL/calculate).
1100 = totalAfterChildrenDeduction (Direkte Bundessteuer after child tax credit).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "CH_382a7"
URL = "https://webcalc.services.zh.ch/ZH-Web-Calculators/calculators/FEDERAL/calculate"
META = {
    "id": ID,
    "country": "CH",
    "tax": "Direct federal income tax (Direkte Bundessteuer — Kantonales Steueramt Zuerich)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://www.zh.ch/de/steuern-finanzen/steuern/steuern-natuerliche-personen/steuererklaerung-natuerliche-personen/steuerrechner.html",
    "kind": "json-api",
    "currency": "CHF",
    "headings": {"1100": "totalAfterChildrenDeduction.value"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "married_2_children", "income_key": "wages", "case": {"age": 40, "married": True, "children": [6, 11]}},
    ],
    "range": [10000, 1000000],
    "step": 1,
    "edges": [],
    "law_urls": [],
    "law_keywords": ["Direkte Bundessteuer", "DBG", "Steuertarif", "Elterntarif"],
}
INPUTS = {
    "taxableIncome (Steuerbares Einkommen, Ziffer 27)": "wages",
    "taxScale (SINGLE / MARRIED_OR_SINGLE_PARENT)": "married / children",
    "childrenNo": "len(children)",
    "taxYear": "2026",
}


def snap(x):
    return int(round(x))


def run(case):
    children = case.get("children") or []
    n_children = len(children) if isinstance(children, (list, tuple)) else int(children)
    married = bool(case.get("married"))
    tax_scale = "MARRIED_OR_SINGLE_PARENT" if (married or n_children > 0) else "SINGLE"
    body = {
        "taxYear": META["tax_year"],
        "taxScale": tax_scale,
        "childrenNo": str(n_children),
        "taxableIncome": str(int(round(case["wages"]))),
        "isLiabilityLessThanAYearOrHasTaxSeparation": False,
    }

    def get():
        st, b = fetch(URL, "POST", json.dumps(body).encode("utf-8"),
                      {"Content-Type": "application/json", "Accept": "application/json"})
        if st != 200:
            raise FetchError("HTTP %s" % st)
        return b

    def parse(b):
        r = json.loads(b)
        if r.get("errors"):
            raise FetchError("API errors: %s" % r["errors"])
        node = r.get("totalAfterChildrenDeduction") or r.get("totalFederalTax")
        val = 0.0 if (node is None or node.get("value") is None) else float(node["value"])
        return {"1100": val}

    return cached(ID, body, get, parse)
