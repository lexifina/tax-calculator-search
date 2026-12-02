"""Switzerland: Ausilio per il calcolo dei contributi degli indipendenti (AVS/AI/IPG).
Computes social security contributions: AVS/AI/IPG (OECD 2300) for self-employed persons based on income.
URL: https://www.ahv-iv.ch/it/Assicurazioni-sociali/Assicurazione-vecchiaia-e-superstiti-AVS/Ausilio-per-il-calcolo/Calcolo-dei-contributi-degli-indipendenti
Evaluated in headless Chromium via Playwright (AngularJS single-page app)."""
import atexit, json, os, re, sys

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

ID = "CH_ahvivcalcolode"
URL = "https://www.ahv-iv.ch/it/Assicurazioni-sociali/Assicurazione-vecchiaia-e-superstiti-AVS/Ausilio-per-il-calcolo/Calcolo-dei-contributi-degli-indipendenti"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Calcolo dei contributi degli indipendenti (AVS/AI/IPG)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "CHF",
    "headings": {
        "2300": "AVS/AI/APG",
    },
    "families": [
        {
            "name": "single_selfemployed",
            "income_key": "selfEmployment",
            "range": [5000, 120000],
            "step": 5000,
            "case": {"age": 40, "married": False, "children": []},
        },
    ],
    "range": [5000, 120000],
    "step": 5000,
}

INPUTS = {
    "Einkommen_Value": "tax-assessed income n with n + contribution(n) = selfEmployment (R3, see run)",
    "Beitragsjahr_Value": "2026 (fixed)",
    "Kanton_Value": "Argovia (fixed)",
    "Eigenkapital_Value": "0 (fixed)",
    "Altersrentner_Value": "no (fixed)",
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
    ctx = browser.new_context(locale="it-CH")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("input[ng-model*='Einkommen']", timeout=15000)
    try:
        page.select_option("select[ng-model='vm.Data.Beitragsjahr_Value']", label="2026")
    except Exception:
        pass
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(amount):
    fd = net._wait_turn("www.ahv-iv.ch"); os.close(fd)
    page = _get_page()
    inp = page.locator("input[ng-model*='Einkommen']")
    inp.fill(str(amount))
    page.click("text=Calcolare")
    page.wait_for_timeout(100)
    rows = page.eval_on_selector_all(
        "table tr",
        "rows => rows.map(r => Array.from(r.querySelectorAll('th, td')).map(td => td.innerText.trim()))",
    )
    for r in rows:
        if len(r) >= 3 and r[0].startswith("AVS/AI/APG"):
            val_str = r[2].replace("'", "").replace(",", "").strip()
            val = round(float(val_str), 2)
            return json.dumps({"selfEmployment": amount, "2300": val}).encode("utf-8")
    raise FetchError(f"AVS/AI/APG row not found in page for amount {amount}")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"2300": float(d["2300"])}


def snap(x):
    return int(round(x / 1000.0)) * 1000


def _calc(n):
    """the calculator's AHV/IV/EO contribution for a tax-assessed income n (one cached request per n)"""
    key = {"selfEmployment": n, "year": 2026, "canton": "AG", "capital": 0}
    return cached(ID, key, lambda: _fetch_one(n), _parse, ext="json")


def run(case):
    """R3 (30 Nov 2026), like for like. The calculator's income field is the tax-assessed net income, i.e. AFTER the personal
    AHV/IV/EO contributions were deducted; it grosses it up by those contributions to the contributory income (AHVG Art. 9 Abs. 4,
    AHVV Art. 23). The model's selfEmployment is the contributory income itself (its contribution is rate x selfEmployment, 10 %
    above the sliding scale). So the calculator gets n with n + contribution(n) = selfEmployment: n0 = 0.9 x income (the full-rate
    gross-up), n1 = income - contribution(n0), then secant steps on the calculator's own figures (at most 6 requests per case).
    Before R3 the income went in as n directly, so above the sliding scale the calculator showed income / 0.9 x 10 %."""
    s = max(0, snap(float(case.get("selfEmployment", 0) or 0)))
    seen, fv = {}, {}

    def f(n):
        r = _calc(n); seen[n] = r; fv[n] = n + r["outputs"]["2300"] - s
        return fv[n]

    n0 = int(round(0.9 * s)); f0 = f(n0)
    n1 = max(0, int(round(n0 - f0)))
    if n1 != n0:
        f1 = f(n1)
        for _ in range(4):
            if abs(f1) <= 2 or f1 == f0: break
            n2 = max(0, int(round(n1 - f1 * (n1 - n0) / (f1 - f0))))
            if n2 in seen: break
            n0, f0, n1, f1 = n1, f1, n2, f(n2)
    best = min(fv, key=lambda n: abs(fv[n]))
    r = seen[best]
    out = dict(r["outputs"])
    return {"outputs": out, "raw_file": r["raw_file"], "note": "tax-assessed income sent %d; grossed-up base %d; model income %d"
            % (best, best + out["2300"], s)}

