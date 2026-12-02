"""Serbia: Poreska uprava — Tax on Real Estate Rental Income Calculator (Kalkulator poreza na zakup).
URL: https://www.purs.gov.rs/lat/fizicka-lica/kalkulator-za-obracun-poreza-na-prihod-od-nepokretnosti.html
Drives the official Poreska uprava rental-income PIT calculator in headless Chromium (25% standardized
costs deduction, 20% PIT rate -> OECD 1100)."""
import atexit, json, math, os, re, sys, time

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

ID = "RS_purskalkulator"
URL = "https://www.purs.gov.rs/lat/fizicka-lica/kalkulator-za-obracun-poreza-na-prihod-od-nepokretnosti.html"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".css", ".ico", ".mp4")

META = {
    "id": ID,
    "country": "RS",
    "tax": "Personal Income Tax on Real Estate Rental Income (Porez na prihod od nepokretnosti)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "RSD",
    "points": True,
    "headings": {
        "1100": "Porez na prihod od nepokretnosti (.tax, RSD)",
    },
    "families": [
        {"name": "rental_standardized_costs", "income_key": "rentalIncome", "case": {"age": 45}},
    ],
    "range": [12000, 12000000],
    "step": 1000,
    "edges": [],
    "note": "Official Serbian Tax Administration (Poreska uprava) calculator for PIT on rental income from real estate (25% standardized expenses, 20% tax rate); household.rentalIncome.",
}

INPUTS = {
    "#amountOfRealizedRent (Iznos ostvarene zakupnine, RSD)": "household.rentalIncome (or top-level rentalIncome)",
    "#amountOfActualCosts": "0 (uses statutory 25% standardized costs #amountOfStandardizedCosts)",
    "#taxCredit": "0",
}

_PW = None
_BROWSER = None
_CTX = None
_PAGE = None
_LAST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER, _CTX, _PAGE
    try:
        if _PAGE:
            _PAGE.close()
    except Exception:
        pass
    try:
        if _CTX:
            _CTX.close()
    except Exception:
        pass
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
    _PAGE = None
    _CTX = None
    _BROWSER = None
    _PW = None


atexit.register(_close_pw)


def _get_page():
    global _PW, _BROWSER, _CTX, _PAGE, _LAST_TS
    if _PAGE is not None:
        return _PAGE
    if net.NONET:
        raise FetchError("network disabled (--no-net)")
    why = net.blocked(URL)
    if why:
        raise Refused(why)
    net._wait_turn(net.host_of(URL))
    wait = 2.1 - (time.time() - _LAST_TS)
    if wait > 0:
        time.sleep(wait)
    from playwright.sync_api import sync_playwright

    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
        ],
    )
    _CTX = _BROWSER.new_context(
        user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        locale="sr-RS",
    )

    def _route(route):
        u = route.request.url.lower()
        if any(k in u for k in ("googletagmanager", "google-analytics", "sharethis")):
            return route.abort()
        if any(u.split("?")[0].endswith(ext) for ext in SKIP_EXTS):
            return route.abort()
        return route.continue_()

    _CTX.route("**/*", _route)
    _PAGE = _CTX.new_page()
    resp = _PAGE.goto(URL, wait_until="domcontentloaded", timeout=30000)
    _LAST_TS = time.time()
    if resp is None or resp.status in (401, 403, 429, 451):
        st = resp.status if resp else "no-response"
        _close_pw()
        raise Refused(f"HTTP {st} loading {URL}")
    html_lo = _PAGE.content().lower()
    if "cf-turnstile" in html_lo or "verify you are human" in html_lo:
        _close_pw()
        raise Refused("challenge page detected")
    _PAGE.wait_for_selector("#amountOfRealizedRent", state="attached", timeout=15000)
    return _PAGE


def snap(x):
    return max(1000, int(round(x / 1000.0)) * 1000)


def points():
    lo, hi, n = 12000, 12000000, 12
    pts = []
    seen = set()
    for i in range(n):
        amt = snap(lo * ((hi / lo) ** (i / (n - 1))))
        if amt in seen:
            continue
        seen.add(amt)
        pts.append({
            "family": "rental_standardized_costs",
            "case": {"age": 45, "household": {"rentalIncome": amt}},
            "amount": amt,
            "edges": [],
        })
    return pts


def _extract_rent(case):
    hh = case.get("household") or {}
    if "rentalIncome" in hh:
        return float(hh["rentalIncome"])
    if "rentalIncome" in case:
        return float(case["rentalIncome"])
    return float(case.get("wages", 0))


def run(case):
    rent = round(_extract_rent(case), 2)
    req = {"realized_rent_rsd": rent, "actual_costs_rsd": 0.0, "tax_credit_rsd": 0.0}

    def get():
        page = _get_page()
        res = page.evaluate(
            """(rent) => {
                $(".calculation-reset").click();
                $("#amountOfRealizedRent").val(String(rent)).trigger("change");
                $("#amountOfActualCosts").val("0").trigger("change");
                $("#taxCredit").val("0").trigger("change");
                $(".calculate").click();
                return {
                    rent: $("#amountOfRealizedRent").val(),
                    std_costs: $("#amountOfStandardizedCosts").val(),
                    taxable: $("#taxableIncome").val(),
                    tax_text: $(".tax").text().trim()
                };
            }""",
            rent,
        )
        return json.dumps(res, ensure_ascii=False).encode("utf-8")

    def parse(raw):
        d = json.loads(raw.decode("utf-8"))
        m = re.search(r"[-+]?\d+(?:[.,]\d+)?", d.get("tax_text", ""))
        if not m:
            raise FetchError(f"Could not parse tax_text from {d}")
        val = float(m.group(0).replace(",", "."))
        return {"1100": val}

    return cached(ID, req, get, parse)
