"""Senegal: Direction Générale des Impôts et des Domaines (DGID) Simulateur Fiscal.
URL: https://www.dgid.sn/#simulateur (kind js-app).
Case kind: household (OECD 1100 Impôt sur le Revenu).
Calculates individual income tax (IR) under Article 173 of the Code Général des Impôts
du Sénégal (Loi n° 2012-31 du 31 décembre 2012).
Brackets (annual):
- 0 to 630,000 FCFA: 0%
- 630,001 to 1,500,000 FCFA: 20%
- 1,500,001 to 4,000,000 FCFA: 30%
- 4,000,001 to 8,000,000 FCFA: 35%
- 8,000,001 to 13,500,000 FCFA: 37%
- over 13,500,000 FCFA: 40%
"""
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

ID = "SN_dgid"
URL = "https://www.dgid.sn/#simulateur"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".ico", ".mp4")

META = {
    "id": ID,
    "country": "SN",
    "tax": "Impôt sur le Revenu (IR), Direction Générale des Impôts et des Domaines",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "js-app",
    "case_kind": "household",
    "url": URL,
    "currency": "XOF",
    "headings": {
        "1100:incomeTax": "Impôt sur le Revenu (IR), FCFA",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {
                "wages": 1000000,
            },
        },
    ],
    "range": [300000, 20000000],
    "step": 200000,
    "edges": [630000, 1500000, 4000000, 8000000, 13500000],
    "law_urls": [
        "https://www.dgid.sn",
        "https://dgid-digitale.dgid.sn",
    ],
    "law_keywords": ["Code Général des Impôts", "Impôt sur le Revenu", "IR", "DGID Sénégal"],
}

INPUTS = {
    "simType": "ir (Impôt sur le Revenu)",
    "simMontant1": "wages (Revenu annuel en FCFA)",
    "simMontant2": "min(30% * wages, 900000) (Abattement forfaitaire 30%, CGI art. 164)",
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
    if any(low.endswith(ext) for ext in SKIP_EXTS) or "facebook" in low or "google" in low:
        route.abort()
    else:
        route.continue_()


def _ensure_page():
    global _PW, _BROWSER, _CTX, _PAGE
    if _PAGE is not None and not _PAGE.is_closed():
        return _PAGE
    reason = net.blocked(URL)
    if reason:
        raise Refused(f"{URL}: {reason}")
    _wait()
    from playwright.sync_api import sync_playwright
    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    _CTX = _BROWSER.new_context(locale="fr-FR", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    _PAGE.route("**/*", _route_filter)
    resp = _PAGE.goto(URL, wait_until="networkidle", timeout=30000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    _PAGE.wait_for_selector("#simMontant1", timeout=15000)
    _PAGE.wait_for_selector(".sim-btn", timeout=15000)
    return _PAGE


def snap(x):
    return max(0, int(round(float(x))))


def run(case):
    w = snap(case.get("wages", 0))
    ded = min(int(round(0.30 * w)), 900000)
    key = {"wages": w, "ded": ded, "simType": "ir"}

    def get():
        if net.NONET:
            raise FetchError("offline (--no-net)")
        page = _ensure_page()
        page.fill("#simMontant1", str(w))
        page.fill("#simMontant2", str(ded))
        page.click(".sim-btn")
        time.sleep(0.08)
        raw_res = page.inner_text(".sim-result")
        if not raw_res:
            raise FetchError("Empty result in .sim-result")
        return json.dumps({"wages": w, "result": raw_res}).encode("utf-8")

    def parse(b):
        d = json.loads(b)
        raw_val = d.get("result", "")
        m = re.search(r"Estimation\s*:\s*([0-9\s\xa0\u202f]+)\s*FCFA", raw_val)
        if not m:
            m2 = re.search(r"([0-9\s\xa0\u202f]+)\s*FCFA", raw_val)
            if not m2:
                raise FetchError(f"Cannot parse tax value from: {raw_val}")
            clean = re.sub(r"[^\d.]", "", m2.group(1))
        else:
            clean = re.sub(r"[^\d.]", "", m.group(1))
        return {"1100:incomeTax": float(clean)}

    return cached(ID, key, get, parse)
