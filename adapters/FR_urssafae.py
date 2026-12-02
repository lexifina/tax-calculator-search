"""France: URSSAF Mon-entreprise Auto-entrepreneur simulator (2026).
URL: https://mon-entreprise.urssaf.fr/simulateurs/auto-entrepreneur (kind js-app).
Computes annual self-employed social contributions (Cotisations et contributions, 2300)
and personal income tax under standard progressive scale (Impôt sur le revenu, 1100)
for a single auto-entrepreneur (default activity: vente de marchandises / micro-BIC,
annual turnover up to 188,700 EUR)."""
import atexit, fcntl, json, os, re, sys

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

ID = "FR_urssafae"
URL = "https://mon-entreprise.urssaf.fr/simulateurs/auto-entrepreneur"
HOST = net.host_of(URL)

META = {
    "id": ID,
    "country": "FR",
    "tax": "URSSAF mon-entreprise: auto-entrepreneur contributions and income tax",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "1100": "Impôt sur le revenu (€/an, barème standard)",
        "2300": "Cotisations et contributions sociales (€/an) - CFP (0.1 % of turnover, commercant)",
    },
    # R1 30 Nov: the model reads micro receipts only as adult businessRevenue with simplifiedRegime and businessActivity (the old
    # top-level selfEmployment was read as a declared profit: no micro-social contributions, no 71 % abatement). No top-level case
    # key reaches the adult record, so points() gives the grid (the turnovers already fetched). The page's total includes the CFP
    # (0.1 % of turnover, Code du travail L. 6331-48), which the model books nowhere; it is taken off. The page rounds the monthly
    # contributions to the euro (up to about 6 EUR a year).
    "points": True,
    "families": [
        {"name": "single_ae", "case": {"age": 40, "adult": {"simplifiedRegime": True, "businessActivity": "goods"}}, "income_key": "businessRevenue"},
    ],
    "range": [5000, 185000],
    "step": 5000,
    "note": "Single auto-entrepreneur, default micro-BIC vente de marchandises, annual turnover (2026 simulator).",
}

INPUTS = {
    "dirigeant___auto-entrepreneur___chiffre_d'affaires-input": "selfEmployment",
}


def snap(x):
    return round(float(x), 2)


_PW = None
_BROWSER = None
_PAGE = None


def _close():
    global _PW, _BROWSER, _PAGE
    try:
        if _PAGE:
            _PAGE.context.close()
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
    _BROWSER = None
    _PW = None


atexit.register(_close)


def _wait_turn():
    why = net.blocked(URL)
    if why:
        raise Refused(f"{HOST}: {why}")
    fd = net._wait_turn(HOST)
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


def _parse_eur(text):
    s = re.sub(r"[\s\u00a0\u202f€a-zA-Z/]+", "", str(text)).replace(",", ".")
    if not s:
        raise ValueError(f"empty EUR value: {text!r}")
    return float(s)


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is not None:
        return _PAGE
    from playwright.sync_api import sync_playwright
    _wait_turn()
    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    ctx = _BROWSER.new_context(locale="fr-FR")
    page = ctx.new_page()
    resp = page.goto(URL, wait_until="networkidle", timeout=35000)
    st = resp.status if resp else 0
    low = (page.content() or "")[:4000].lower()
    if st in (401, 403, 429) or "cf-challenge" in low:
        net._log_refusal(URL, f"HTTP {st} / challenge page")
        raise Refused(f"{HOST} answered {st}")
    page.wait_for_timeout(1200)
    ann = page.locator("label[for=\"input-radio-€/an\"]")
    if ann.count():
        ann.first.click()
        page.wait_for_timeout(400)
    _PAGE = page
    return page


def _eval_once(req, ca):
    page = _get_page()
    inp = page.locator("[id*=\"chiffre_d\"][id$=\"-input\"]").first
    inp.click()
    inp.fill(str(ca))
    inp.press("Tab")
    page.wait_for_timeout(450)
    net_val = _parse_eur(page.locator("[id=\"dirigeant___auto-entrepreneur___revenu_net-input\"]").input_value())
    after_tax = _parse_eur(page.locator("[id=\"dirigeant___auto-entrepreneur___revenu_net___après_impôt-input\"]").input_value())
    txt = page.inner_text("main")
    m_cot = re.search(r"Cotisations et contributions\s+([0-9\s\u00a0\u202f,]+)\s*€/an", txt)
    m_ir = re.search(r"Impôt sur le revenu\s+([0-9\s\u00a0\u202f,]+)\s*€/an", txt)
    cot = _parse_eur(m_cot.group(1)) if m_cot else round(ca - net_val, 2)
    ir = _parse_eur(m_ir.group(1)) if m_ir else round(net_val - after_tax, 2)
    out = {
        "inputs": req,
        "revenu_net": net_val,
        "apres_impot": after_tax,
        "impot_1100": round(ir, 2),
        "cotisations_2300": round(cot, 2),
    }
    return json.dumps(out, ensure_ascii=False).encode("utf-8")


AMOUNTS = [5000, 5572, 6210, 6601, 7174, 7995, 8714, 9577, 10673, 11472, 12332, 13255, 14772, 15878, 17695, 18075, 19020, 20444,
           22783, 24489, 26323, 27291, 30256, 30867, 33894, 35561, 39160, 40600, 45245, 48634, 54198, 60399, 64922, 69784, 77768,
           80628, 83593, 88085, 96582, 100133, 107632, 119946, 133670, 143680, 160119, 172111, 180333, 185000]
CFP_RATE = 0.001


def points():
    return [{"family": "single_ae", "case": {"age": 40, "adult": {"businessRevenue": a, "simplifiedRegime": True, "businessActivity": "goods"}},
             "amount": a, "edges": []} for a in AMOUNTS]


def run(case):
    ca = int(round(float((case.get("adult") or {}).get("businessRevenue", case.get("selfEmployment", 0)) or 0)))
    req = {"tax_year": "2026", "selfEmployment": ca}

    def get():
        if ca <= 0:
            return json.dumps({"inputs": req, "revenu_net": 0.0, "apres_impot": 0.0, "impot_1100": 0.0, "cotisations_2300": 0.0}).encode("utf-8")
        if getattr(net, "NONET", False):
            raise FetchError("offline (--no-net)")
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req, ca)
            except Refused:
                raise
            except Exception as e:
                last_err = e
                _close()
        raise FetchError(f"{ID}: {last_err}")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {
            "1100": float(d["impot_1100"]),
            "2300": round(float(d["cotisations_2300"]) - CFP_RATE * ca, 2) if float(d["cotisations_2300"]) > 0 else 0.0,
        }

    return cached(ID, req, get, parse)
