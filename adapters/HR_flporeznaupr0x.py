"""Official annual personal income tax calculator of the Croatian Tax Administration
(Porezna uprava, kalkulator.porezna-uprava.hr).
Calculates annual income tax (1100) including municipal rates (Grad Zagreb).
"""

from __future__ import annotations

import atexit
import json
import os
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "HR_flporeznaupr0x"
URL = "https://kalkulator.porezna-uprava.hr/"

META = {
    "id": ID,
    "country": "HR",
    "tax": "Personal Income Tax (Porez na dohodak — godišnji obračun)",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "js-app",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "1100": "-razlika (post-youth-reduction)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "youth_u25", "income_key": "wages", "case": {"age": 24}},
        {"name": "youth_26_30", "income_key": "wages", "case": {"age": 28}},
        {"name": "family_2c", "income_key": "wages", "case": {"age": 40, "children": [7, 10]}},
    ],
    "range": [10000, 100000],
    "step": 100,
}

INPUTS = {
    "primitak": "wages",
    "godine": "age",
    "children": "children",
}

_PAGE = None
_PW = None
_BROWSER = None
_LAST_CALL = 0.0

def _get_page():
    global _PAGE, _PW, _BROWSER
    if _PAGE is not None:
        try:
            if not _PAGE.is_closed():
                return _PAGE
        except Exception:
            pass
    from playwright.sync_api import sync_playwright
    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
    )
    ctx = _BROWSER.new_context()
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=60000)
    _PAGE = page
    return _PAGE

def _close():
    global _PAGE, _BROWSER, _PW
    try:
        if _BROWSER:
            _BROWSER.close()
    except Exception:
        pass
    try:
        if _PW:
            _PW.stop()
    except Exception:
        pass

atexit.register(_close)

def _wait():
    global _LAST_CALL
    now = time.time()
    dt = now - _LAST_CALL
    if dt < 2.0:
        time.sleep(2.0 - dt)
    _LAST_CALL = time.time()

def _calc(wages: float, age: int, children: int = 0) -> float:
    page = _get_page()
    _wait()

    res = page.evaluate("""(args) => {
        const wages = args.wages;
        const age = args.age;
        const children = args.children;

        const el = document.querySelector("[ng-controller='HomeCtrl']");
        if (!el) return null;
        const s = angular.element(el).scope();
        if (!s) return null;

        s.osnovno.comboYear = 1;
        s.comboGodinaChanged();

        if (age <= 25) {
            s.osnovno.kategorija = "1";
        } else if (age <= 30) {
            s.osnovno.kategorija = "2";
        } else {
            s.osnovno.kategorija = "3";
        }

        s.osnovno.prirezGodisnjaStopa = 136;
        s.comboGodisnjaStopaChanged();

        function fmt(n) {
            return (Math.round(n * 100) / 100).toFixed(2).replace(".", ",");
        }

        s.osnovno.brutoIsplaceno = fmt(wages);

        const m = wages / 12.0;
        let baseMio1 = m;
        if (m >= 700.0 && m <= 1300.0) {
            baseMio1 = Math.max(0, m - 0.5 * (1300.0 - m));
        }
        const monthlyMio1 = baseMio1 * 0.15;
        const monthlyMio2 = m * 0.05;
        const annualDoprinos = (monthlyMio1 + monthlyMio2) * 12.0;
        s.osnovno.doprinosUplaceno = fmt(annualDoprinos);

        const childFactors = [3600.0, 5040.0, 7200.0, 10080.0, 13680.0];
        let allowance = 7200.0;
        for (let i = 0; i < children; i++) {
            if (i < childFactors.length) {
                allowance += childFactors[i];
            } else {
                allowance += 13680.0 + (i - 4) * 4320.0;
            }
        }
        s.osnovno.osobniOdbitak = fmt(allowance);
        s.osnovno.porezPrirezUplaceno = "0";

        s.$apply();
        s.onBtnRacunaj();

        const tax = -parseFloat(s.izracun.razlika);
        return isNaN(tax) ? 0.0 : tax;
    }""", {"wages": wages, "age": age, "children": children})

    if res is None:
        raise FetchError("Failed to calculate in page evaluate")
    return float(res)

def run(case: dict) -> dict:
    wages = float(case.get("wages", 0.0))
    age = int(case.get("age", 40))
    raw_children = case.get("children", [])
    if isinstance(raw_children, list):
        children = len(raw_children)
    else:
        children = int(raw_children or 0)

    key_inputs = {
        "wages": snap(wages),
        "age": age,
        "children": children,
        "field": "neg_razlika",
    }

    def fetch_fn():
        if getattr(net, "NONET", False):
            raise FetchError("offline (--no-net)")
        if key_inputs["wages"] <= 0:
            tax = 0.0
        else:
            tax = _calc(key_inputs["wages"], key_inputs["age"], key_inputs["children"])
        return json.dumps({"1100": round(tax, 2)}).encode("utf-8")

    def parse_fn(b: bytes) -> dict:
        d = json.loads(b.decode("utf-8"))
        return {"1100": float(d["1100"])}

    return cached(ID, key_inputs, fetch_fn, parse_fn)

def snap(x: float) -> float:
    return round(float(x), 2)
