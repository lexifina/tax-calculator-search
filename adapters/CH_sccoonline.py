"""Switzerland: Canton de Neuchâtel — Impôt sur les gains immobiliers (IGI).
URL: https://sccoonlinecalculatorigi.ne.ch/
Client-side JavaScript calculator running in headless Chromium via Playwright.
case_kind: transfer (OECD 4400).
Calculates cantonal and communal real estate capital gains tax on the alienation of real property.
"""

import atexit
import json
import os
import sys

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

ID = "CH_sccoonline"
URL = "https://sccoonlinecalculatorigi.ne.ch/"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Neuchâtel impôt sur les gains immobiliers (IGI)",
    "tax_year": "2024",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "case_kind": "transfer",
    "currency": "CHF",
    "headings": {
        "4400": "Total impôt sur les gains immobiliers dû (#totImpot), CHF",
    },
    "families": [
        {
            "name": "property_gain_4yr",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "region": "NE",
                "date": "2024-01-01",
            },
        },
        {
            "name": "property_gain_2yr",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "region": "NE",
                "date": "2024-01-01",
                "holding_years": 2,
            },
        },
    ],
    "range": [10000, 500000],
    "step": 5000,
    "edges": [5000, 10000, 30000, 50000, 75000, 100000, 135000],
    "law_urls": [
        "https://www.ne.ch/autorites/DFS/SCCO/immobiliers/impot-vente/Pages/Calcul-impot.aspx"
    ],
    "law_keywords": [
        "Loi sur les contributions directes",
        "LCdir",
        "gains immobiliers",
        "Neuchâtel",
    ],
}

INPUTS = {
    "olstParts": "1 (une date unique) (fixed)",
    "datePromAchat0": "01.01.2020 (4yr) / 01.01.2022 (2yr) (purchase date)",
    "datePromVente0": "01.01.2024 (sale date)",
    "dateTransfertPropriete0": "01.01.2024 (transfer date)",
    "montPrixAcquis0": "0 (acquisition price, gain = alienation price)",
    "montPrixAlien0": "price (alienation/sale price)",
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
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector('input[name="datePromAchat0"]', timeout=15000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(price, holding_years):
    page = _get_page()

    if holding_years == 2:
        date_achat = "01.01.2022"
    else:
        date_achat = "01.01.2020"
    date_vente = "01.01.2024"

    page.fill('input[name="datePromAchat0"]', date_achat)
    page.fill('input[name="datePromVente0"]', date_vente)
    page.fill('input[name="dateTransfertPropriete0"]', date_vente)
    page.fill('input[name="montPrixAcquis0"]', "0")
    page.fill('input[name="montPrixAlien0"]', str(int(price)))

    page.click('input[onclick*="displayResults"]')

    tot_str = page.input_value("input#totImpot")
    tot_clean = tot_str.replace("'", "").replace(" ", "").replace("\xa0", "")
    try:
        tot_val = round(float(tot_clean), 2)
    except ValueError:
        raise FetchError(f"Unable to parse total tax from: {tot_str}")

    return json.dumps({
        "price": price,
        "holding_years": holding_years,
        "date_achat": date_achat,
        "date_vente": date_vente,
        "totImpot": tot_str,
        "4400": tot_val,
    }).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"4400": float(d["4400"])}


def snap(x):
    return int(round(x / 1000.0)) * 1000


def run(case):
    price = snap(float(case.get("price", 0) or 0))
    holding_years = int(case.get("holding_years", 4))

    key = {"price": price, "holding_years": holding_years}
    return cached(
        ID,
        key,
        lambda: _fetch_one(price, holding_years),
        _parse,
        ext="json",
    )
