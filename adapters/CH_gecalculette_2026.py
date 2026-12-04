"""Switzerland: Geneva Cantonal & Federal withholding tax on wages (Impôt à la source).
URL: https://ge.ch/afcael2pub/calculette/
Evaluated in headless Chromium via Playwright (Vue.js single-page app).
Calculates withholding income tax (OECD 1100)."""
import atexit, json, os, re, sys, time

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

ID = "CH_gecalculette_2026"
URL = "https://ge.ch/afcael2pub/calculette/"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Genève Impôt à la source sur le revenu du travail",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "CHF",
    "headings": {
        "1100": "Montant impôt (en CHF)",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": []},
        },
        {
            "name": "single_1child",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": [8]},
        },
        {
            "name": "married_0children",
            "income_key": "wages",
            "case": {"age": 40, "married": True, "children": []},
        },
    ],
    "range": [12000, 240000],
    "step": 6000,
    "edges": [0],
}

INPUTS = {
    "selPeriodeFiscale": "2026 (tax year)",
    "selBareme": "A0 (single), H1 (single parent), B0 (married)",
    "revenuContribuable": "wages (CHF)",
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
    page.wait_for_selector("#selPeriodeFiscale", timeout=15000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(wages, bareme):
    page = _get_page()
    time.sleep(1.0)
    btn_autre = page.locator('button:has-text("Autre simulation")')
    if btn_autre.count() > 0 and btn_autre.is_visible():
        btn_autre.click()
        page.wait_for_selector("#revenuContribuable", timeout=10000)

    page.select_option("#selPeriodeFiscale", "2026")
    page.select_option("#selBareme", bareme)
    inp = page.locator("#revenuContribuable")
    inp.click()
    inp.fill("")
    inp.fill(str(int(wages)))

    page.click('button:has-text("Calculer")')
    page.wait_for_selector("#detail", timeout=10000)
    text = page.locator("#detail").inner_text()
    m = re.search(r"Montant impôt\s*\(en CHF\)\s*([\d',.]+)", text)
    if not m:
        raise FetchError(f"Montant impôt (en CHF) not found in detail: {text}")
    val_str = m.group(1).replace("'", "").replace(",", "")
    val = round(float(val_str), 2)
    return json.dumps({"wages": wages, "bareme": bareme, "1100": val}).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1100": float(d["1100"])}


def snap(x):
    return int(round(x / 1200.0)) * 1200


def run(case):
    wages = snap(float(case.get("wages", 0) or 0))
    married = bool(case.get("married", False))
    children = case.get("children") or []
    n = len(children)
    if married:
        bareme = f"B{min(n, 5)}"
    elif n > 0:
        bareme = f"H{min(n, 5)}"
    else:
        bareme = "A0"

    key = {"wages": wages, "bareme": bareme, "year": 2026}
    return cached(ID, key, lambda: _fetch_one(wages, bareme), _parse, ext="json")
