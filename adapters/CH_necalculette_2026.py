"""Switzerland: République et Canton de Neuchâtel — Calcul de l'impôt direct des personnes physiques.
URL: https://sccoonlinecalculatorpp.ne.ch/
Portal: https://www.ne.ch/themes/impots/calculette-et-paiement-de-limpot
Evaluated in headless Chromium via Playwright (client-side JS calculation).
Computes personal income tax (cantonal, communal, and direct federal tax, OECD 1100)."""

import atexit
import json
import os
import re
import sys
import time

HOME = os.path.expanduser("~")
os.environ["LD_LIBRARY_PATH"] = (
    f"{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", f"{HOME}/.cache/ms-playwright")
PW_SITE = f"{HOME}/pw/venv/lib/python3.12/site-packages"
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "CH_necalculette_2026"
URL = "https://sccoonlinecalculatorpp.ne.ch/"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Neuchâtel impôt direct des personnes physiques (communal, cantonal et fédéral)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "CHF",
    "headings": {
        "1100": "Total impôt direct (cantonal, communal et direct fédéral), CHF",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": []},
        },
        {
            "name": "married_2_children",
            "income_key": "wages",
            "case": {"age": 40, "married": True, "children": [6, 11]},
        },
    ],
    "range": [10000, 300000],
    "step": 5000,
    "edges": [],
    "law_urls": ["https://www.ne.ch/themes/impots/calculette-et-paiement-de-limpot"],
    "law_keywords": ["Loi sur les contributions directes", "LCdir", "Impôt sur le revenu", "Neuchâtel"],
}

INPUTS = {
    "year": "2026 (tax year)",
    "locationRate": "Neuchâtel (commune)",
    "married": "single (personne seule sans enfant) / married (personne mariée ou seule avec enfant(s))",
    "nbreChilds": "number of dependent children",
    "detIncome": "wages (revenu déterminant)",
    "taxIncome": "wages (revenu imposable)",
}

_STATE = {"pw": None, "browser": None, "page": None}


def _cleanup():
    try:
        if _STATE["browser"]:
            _STATE["browser"].close()
        if _STATE["pw"]:
            _STATE["pw"].stop()
    except Exception:
        pass


atexit.register(_cleanup)


def _get_page():
    if _STATE["page"] is not None:
        return _STATE["page"]
    if net.NONET:
        raise FetchError("offline (--no-net)")
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(locale="fr-CH")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("#oyear", timeout=15000)
    page.select_option("#oyear", "2026")
    page.wait_for_timeout(500)
    page.select_option("#olocationRate", label="Neuchâtel")
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(wages, married_scale, num_children):
    page = _get_page()

    if married_scale:
        page.locator('input[name="married"][value="married"]').check()
        page.fill("#nbreChilds", str(int(num_children)))
    else:
        page.locator('input[name="married"][value="single"]').check()

    page.fill("#detIncome", str(int(wages)))
    page.fill("#taxIncome", str(int(wages)))
    page.click('input[name="BtnCalculs"]')

    res = page.evaluate(
        """() => ({
            cant: document.getElementById('cantIncomeTax').value,
            com: document.getElementById('comIncomeTax').value,
            fed: document.getElementById('fedIncomeTax').value,
            totalTax: document.getElementById('totalTax').value,
            total: document.getElementById('total').value
        })"""
    )

    tot_str = res.get("total", "").replace("'", "").replace(" ", "")
    try:
        tot_val = round(float(tot_str), 2)
    except ValueError:
        raise FetchError(f"Unable to parse total income tax from: {res}")

    return json.dumps({
        "wages": wages,
        "married_scale": married_scale,
        "num_children": num_children,
        "details": res,
        "1100": tot_val,
    }).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1100": float(d["1100"])}


def snap(x):
    return int(round(x / 1000.0)) * 1000


def run(case):
    wages = snap(float(case.get("wages", 0) or 0))
    married = bool(case.get("married", False))
    children = case.get("children") or []
    n = len(children)
    married_scale = married or (n > 0)

    key = {"wages": wages, "married_scale": married_scale, "children": n, "year": 2026}
    return cached(ID, key, lambda: _fetch_one(wages, married_scale, n), _parse, ext="json")
