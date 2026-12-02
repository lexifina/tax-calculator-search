"""United Arab Emirates: Federal Tax Authority (FTA) VAT 5% Calculator (2025).
URL: https://tax.gov.ae/en/taxes/corporate.tax.aspx (kind js-app).
Drives the official FTA VAT modal (#dialog_vatModal, powered by /js/fta.en.min.js) in headless Chromium
to compute 5% VAT (OECD 5111) from either Amount Before Tax (#txtAmount) or Total Amount After Tax
(#txtAmountAfter)."""
import atexit, json, os, sys, time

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

ID = "AE_ftavat"
URL = "https://tax.gov.ae/en/taxes/corporate.tax.aspx"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".css", ".ico", ".mp4")

META = {
    "id": ID,
    "country": "AE",
    "tax": "Value Added Tax (FTA VAT 5% calculator)",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "js-app",
    "url": URL,
    "currency": "AED",
    "headings": {
        "5111": "VAT 5% (AED) (#txtTaxAmount)",
    },
    "families": [
        {"name": "net_before_tax", "case": {"age": 45, "mode": "net_before_tax"}, "income_key": "amount"},
        {"name": "gross_after_tax", "case": {"age": 45, "mode": "gross_after_tax"}, "income_key": "amount"},
    ],
    "range": [100, 500000],
    "step": 100,
    "points": True,
    "note": "Official UAE FTA VAT 5% calculator modal (#dialog_vatModal) on tax.gov.ae; computes VAT from net (#txtAmount) or gross (#txtAmountAfter).",
}

INPUTS = {
    "mode": "mode (net_before_tax -> #txtAmount, gross_after_tax -> #txtAmountAfter)",
    "amount": "amount (taxable supply amount in AED)",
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


def _route_filter(route):
    u = route.request.url
    low = u.lower().split("?", 1)[0]
    if "tax.gov.ae" not in u or any(low.endswith(ext) for ext in SKIP_EXTS):
        route.abort()
    else:
        route.continue_()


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
    _CTX = _BROWSER.new_context(locale="en-AE", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    _PAGE.route("**/*", _route_filter)
    resp = _PAGE.goto(URL, wait_until="domcontentloaded", timeout=30000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    _PAGE.wait_for_function("() => typeof window.resetVAT === \"function\" && typeof window.openDialog === \"function\"", timeout=15000)
    _PAGE.evaluate("() => { resetVAT(); openDialog(\"dialog_vatModal\", document.body); }")
    _PAGE.wait_for_selector("#txtAmount", timeout=10000)
    return _PAGE


def snap(x):
    return max(0, int(round(float(x))))


def _make_point(family, amount, mode):
    gross = int(round(amount * 1.05)) if mode == "net_before_tax" else int(amount)
    cons = [{"good": "other", "amount": gross}]
    return {
        "family": family,
        "amount": int(amount),
        "edges": [1000, 10000, 375000],
        "case": {
            "wages": 0,
            "age": 45,
            "mode": mode,
            "amount": int(amount),
            "household": {"consumption": cons},
            "ext": {"consumption": cons},
        },
    }


def points():
    pts = []
    for amt in (100, 500, 1000, 5000, 25000, 100000, 500000):
        pts.append(_make_point("net_before_tax", amt, "net_before_tax"))
    for amt in (105, 1050, 10500, 52500, 210000):
        pts.append(_make_point("gross_after_tax", amt, "gross_after_tax"))
    return pts


def run(case):
    mode = str(case.get("mode", "net_before_tax"))
    if mode not in ("net_before_tax", "gross_after_tax"):
        raise ValueError(f"unsupported mode: {mode}")
    amount = snap(case.get("amount", case.get("wages", 0)))
    key = {"mode": mode, "amount": amount}

    def get():
        if getattr(net, "NONET", False):
            raise FetchError("offline (--no-net)")
        page = _ensure_page()
        page.evaluate("() => { resetVAT(); }")
        if mode == "net_before_tax":
            page.fill("#txtAmount", str(amount))
            page.dispatch_event("#txtAmount", "keyup")
        else:
            page.fill("#txtAmountAfter", str(amount))
            page.dispatch_event("#txtAmountAfter", "keyup")
        out = page.evaluate(
            """() => ({
                amount_before_tax: document.querySelector("#txtAmount")?.value || "",
                vat_amount: document.querySelector("#txtTaxAmount")?.value || "",
                amount_after_tax: document.querySelector("#txtAmountAfter")?.value || "",
                title: document.title || "",
                url: location.href,
            })"""
        )
        if out["vat_amount"] == "":
            raise FetchError(f"{ID}: empty #txtTaxAmount for {key}")
        out["mode"] = mode
        out["input_amount"] = amount
        return json.dumps(out, ensure_ascii=False).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"5111": round(float(d["vat_amount"]), 2)}

    return cached(ID, key, get, parse)
