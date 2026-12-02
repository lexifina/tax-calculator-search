"""Wisconsin Department of Revenue Withholding Calculator (kind js-app).

URL: https://www.revenue.wi.gov/Pages/Apps/Withholding-Calculator.aspx
Computes Wisconsin wage withholding tax based on filing status, exemptions, and gross income."""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "US_revenuewithholdin"
URL = "https://www.revenue.wi.gov/Pages/Apps/Withholding-Calculator.aspx"

META = {
    "id": ID,
    "country": "US",
    "tax": "Wisconsin wage withholding tax (DOR Withholding Calculator)",
    "tax_year": "2022",
    "model_year": 2025,
    "kind": "js-app",
    "url": URL,
    "currency": "USD",
    "headings": {
        "1100": "Annual Wisconsin withholding (#result-GrossTax), USD",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35, "married": False, "children": []}},
        {"name": "married", "income_key": "wages", "case": {"age": 35, "married": True, "children": []}},
        {"name": "married_2children", "income_key": "wages", "case": {"age": 35, "married": True, "children": [7, 10]}},
    ],
    "range": [1000, 300000],
    "step": 1000,
    "edges": [12760, 17780, 25520, 25727, 73032, 73630, 280950],
    "law_urls": [URL],
    "law_keywords": ["Wisconsin", "withholding", "DOR", "W-166"],
}

INPUTS = {
    "filingStatusType": "married (1=Single, 2=Married)",
    "exemptions": "1 + (1 if married else 0) + len(children)",
    "income": "wages (annual income with payPeriods=1)",
    "payPeriods": "1 (fixed to annual)",
}

_PW = None
_BROWSER = None
_CTX = None
_PAGE = None
_LAST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER, _CTX, _PAGE
    for obj in (_CTX, _BROWSER):
        try:
            if obj is not None:
                obj.close()
        except Exception:
            pass
    try:
        if _PW is not None:
            _PW.stop()
    except Exception:
        pass
    _PW = _BROWSER = _CTX = _PAGE = None


atexit.register(_close_pw)


def _wait():
    global _LAST_TS
    wait = 2.05 - (time.monotonic() - _LAST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_TS = time.monotonic()


def _ensure_page():
    global _PW, _BROWSER, _CTX, _PAGE
    if _PAGE is not None:
        return _PAGE
    reason = net.blocked(URL)
    if reason:
        raise Refused(f"{URL}: {reason}")
    _wait()
    from playwright.sync_api import sync_playwright

    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    _CTX = _BROWSER.new_context(viewport={"width": 1280, "height": 800})
    _PAGE = _CTX.new_page()
    resp = _PAGE.goto(URL, wait_until="domcontentloaded", timeout=20000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    _PAGE.wait_for_selector("#calculateButton", timeout=10000)
    return _PAGE


def snap(x):
    return max(0, int(round(float(x) / 1000.0)) * 1000)


def _fetch(params):
    wages = params["wages"]
    status = params["status"]
    exemptions = params["exemptions"]
    if wages <= 0:
        return json.dumps({"wages": wages, "status": status, "exemptions": exemptions, "gross_tax": 0.0}).encode("utf-8")
    if getattr(net, "NONET", False):
        raise FetchError("offline (--no-net)")
    page = _ensure_page()
    gross_str = page.evaluate(
        """(p) => {
            jQuery('#filingStatusType').val(String(p.status));
            jQuery('#exemptions').val(String(p.exemptions));
            jQuery('#income').val(String(p.wages));
            jQuery('#payPeriods').val('1');
            jQuery('#calculateButton').click();
            return jQuery('#result-GrossTax').text();
        }""",
        {"status": status, "exemptions": exemptions, "wages": wages},
    )
    clean = re.sub(r"[^\d.]", "", gross_str or "")
    gross_val = float(clean) if clean else 0.0
    return json.dumps({"wages": wages, "status": status, "exemptions": exemptions, "gross_tax": gross_val}).encode("utf-8")


def _parse(b):
    d = json.loads(b.decode("utf-8"))
    return {"1100": round(float(d.get("gross_tax", 0.0)), 2)}


def run(case):
    wages = snap(case.get("wages", 0))
    married = bool(case.get("married", False))
    status = 2 if married else 1
    ch = case.get("children", [])
    children_cnt = len(ch) if isinstance(ch, list) else int(ch)
    exemptions = 1 + (1 if married else 0) + children_cnt
    params = {"wages": wages, "status": status, "exemptions": exemptions}
    return cached(ID, params, lambda: _fetch(params), _parse)
