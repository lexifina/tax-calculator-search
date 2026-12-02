"""UK (Wales): Welsh Revenue Authority Land Transaction Tax Multiple Dwellings Relief calculator (2026).
URL: https://services.wra.gov.wales/multiple-dwellings-relief-calculator?lang=en (kind js-app).
Computes Welsh Land Transaction Tax (LTT, OECD 4400) for multiple-dwelling residential purchases
with no additional non-dwelling land, under higher residential rates (from 11 Dec 2024) and
MDR minimum 3% rule (from 13 Feb 2026), effective date 01/06/2026."""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "UK_wra"
URL = "https://services.wra.gov.wales/multiple-dwellings-relief-calculator?lang=en"
HOST = net.host_of(URL)
EFFECTIVE_DATE = "01/06/2026"

META = {
    "id": ID,
    "country": "UK",
    "tax": "Wales Land Transaction Tax (LTT) Multiple Dwellings Relief (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "GBP",
    "headings": {
        "4400": "Total tax due (Wales LTT with Multiple Dwellings Relief, GBP)",
    },
    "families": [
        {"name": "higher_2dw", "case": {"age": 45}, "income_key": "price"},
        {"name": "higher_3dw", "case": {"age": 45}, "income_key": "price"},
        {"name": "main_2dw", "case": {"age": 45}, "income_key": "price"},
    ],
    "range": [150000, 2000000],
    "step": 10000,
    "points": True,
    "note": "WRA LTT MDR calculator (effective date 01/06/2026; 3% MDR floor from 13 Feb 2026; dwellings only, no other land).",
}

INPUTS = {
    "dateField": "model_year (01/06/2026)",
    "isOtherLandInput": "False (dwellings only)",
    "transactionRateInput": "higher_rates (HigherRates / MainRates)",
    "priceField": "price (total dwelling purchase price, GBP)",
    "numberField": "dwellings (number of dwellings purchased)",
}


def snap(x):
    return max(40000, int(round(x / 10000.0)) * 10000)


def _make_point(family, price, dwellings, higher_rates):
    pur = {
        "kind": "home",
        "price": price,
        "region": "Wales",
        "additionalHome": bool(higher_rates),
    }
    return {
        "family": family,
        "amount": price,
        "edges": [360000, 450000, 500000, 800000, 1500000],
        "case": {
            "wages": 0,
            "age": 45,
            "price": price,
            "dwellings": dwellings,
            "higher_rates": bool(higher_rates),
            "household": {"purchases": [pur]},
            "ext": {"purchases": [pur]},
        },
    }


def points():
    pts = []
    for price in (200000, 360000, 500000, 800000, 1500000):
        pts.append(_make_point("higher_2dw", price, 2, True))
    for price in (300000, 600000, 1200000):
        pts.append(_make_point("higher_3dw", price, 3, True))
    for price in (300000, 500000, 900000, 1600000):
        pts.append(_make_point("main_2dw", price, 2, False))
    return pts


_STATE = {}


def _close_browser():
    for k in ("page", "ctx", "browser", "pw"):
        obj = _STATE.pop(k, None)
        if obj is not None:
            try:
                if k == "pw":
                    obj.stop()
                else:
                    obj.close()
            except Exception:
                pass


atexit.register(_close_browser)


def _get_page():
    if "page" in _STATE:
        return _STATE["page"]
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(locale="en-GB")
    page = ctx.new_page()
    _STATE.update({"pw": pw, "browser": browser, "ctx": ctx, "page": page})
    return page


def _query(price, dwellings, higher_rates):
    _lock_fd = net._wait_turn(HOST)
    os.close(_lock_fd)
    page = _get_page()
    page.goto("about:blank")
    resp = page.goto(URL, wait_until="domcontentloaded", timeout=20000)
    status = resp.status if resp else 0
    if status in (401, 403, 429):
        raise Refused(f"HTTP {status} from {URL}")
    page.wait_for_selector("#dateField", timeout=15000)
    body0 = page.inner_text("body")
    if re.search(r"verify you are human|access denied", body0, re.I):
        raise Refused("challenge page on WRA")

    # Step 1: effective date
    page.fill("#dateField", EFFECTIVE_DATE)
    page.click("#nextButton")
    # Step 2: other land -> No
    page.wait_for_selector("#isOtherLandInput-False", timeout=10000)
    page.locator("#isOtherLandInput-False").check(force=True)
    page.click("#nextButton")
    # Step 3: higher rates -> HigherRates or MainRates
    rate_id = "#transactionRateInput-HigherRates" if higher_rates else "#transactionRateInput-MainRates"
    page.wait_for_selector(rate_id, timeout=10000)
    page.locator(rate_id).check(force=True)
    page.click("#nextButton")
    # Step 4: purchase price for dwellings
    page.wait_for_selector("#priceField", timeout=10000)
    page.fill("#priceField", str(int(price)))
    page.click("#nextButton")
    # Step 5: number of dwellings
    page.wait_for_selector("#numberField", timeout=10000)
    page.fill("#numberField", str(int(dwellings)))
    page.click("#calculateButton")

    page.wait_for_function(
        "() => document.body.innerText.includes(\"Total tax due\")",
        timeout=15000,
    )
    txt = page.inner_text("main") if page.locator("main").count() else page.inner_text("body")
    m = re.search(r"Total tax due\s*£\s*([0-9,]+(?:\.[0-9]+)?)", txt)
    if not m:
        raise FetchError(f"Could not parse Total tax due from WRA output: {txt[:300]}")
    tax = float(m.group(1).replace(",", ""))
    payload = {
        "effective_date": EFFECTIVE_DATE,
        "price": int(price),
        "dwellings": int(dwellings),
        "higher_rates": bool(higher_rates),
        "total_tax_due": tax,
        "text_excerpt": txt[:600],
    }
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode("utf-8"))
    return {"4400": round(float(d["total_tax_due"]), 2)}


def run(case):
    price = int(round(case.get("price", 500000)))
    dwellings = int(case.get("dwellings", 2))
    higher_rates = bool(case.get("higher_rates", True))
    key_inputs = {
        "effective_date": EFFECTIVE_DATE,
        "price": price,
        "dwellings": dwellings,
        "higher_rates": higher_rates,
    }
    res = cached(
        ID,
        key_inputs,
        lambda: _query(price, dwellings, higher_rates),
        _parse,
        ext="json",
    )
    return res
