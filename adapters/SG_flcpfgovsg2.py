"""Adapter for Singapore CPFB Self-Employed MediSave Contribution Calculator.

URL: https://www.cpf.gov.sg/member/tools-and-services/calculators/self-employed-medisave-contribution-calculator (kind js-app).
Computes annual compulsory MediSave contributions payable by self-employed persons (non-pensioner,
non-platform net trade income) for work year 2025 via the official AEM Adaptive Form in headless Chromium."""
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

ID = "SG_flcpfgovsg2"
URL = "https://www.cpf.gov.sg/member/tools-and-services/calculators/self-employed-medisave-contribution-calculator"

META = {
    "id": ID,
    "country": "SG",
    "tax": "CPFB Self-Employed MediSave Social Security Contributions",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "js-app",
    "url": URL,
    "currency": "SGD",
    "headings": {
        "2300": "MediSave contribution payable (calculated_field, SGD/year)",
    },
    "families": [
        {"name": "single_30", "case": {"age": 30}, "income_key": "selfEmployment"},
        {"name": "single_40", "case": {"age": 40}, "income_key": "selfEmployment"},
        {"name": "single_47", "case": {"age": 47}, "income_key": "selfEmployment"},
        {"name": "single_55", "case": {"age": 55}, "income_key": "selfEmployment"},
    ],
    "range": (3000, 120000),
    "step": 100,
    "edges": [6000, 12000, 18000, 88800],
}

INPUTS = {
    "input_annual_net_trade_income": "selfEmployment (annual net trade income in SGD)",
    "input_annual_pw_net_earning": "0 (non-platform self-employed trade income)",
    "input_date_of_birth": "(2025 - age)-01-01 (age as at 1 Jan 2025)",
    "input_contribution_group": "0 (non-pensioner)",
    "input_contribution_year": "2025 (work year)",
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
    _CTX = _BROWSER.new_context(locale="en-SG", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    resp = _PAGE.goto(URL, wait_until="networkidle", timeout=30000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    _PAGE.wait_for_function(
        "() => Boolean(window.guideBridge && window.guideBridge.isConnected())",
        timeout=15000,
    )
    return _PAGE


def snap(x):
    return max(0, int(round(float(x) / 100.0)) * 100)


def _fetch(params):
    nti = params["nti"]
    age = params["age"]
    year = params["year"]
    if nti <= 0:
        return json.dumps({"calculated_field": "$0.00", "medisave_payable": 0.0, "year": year}).encode("utf-8")
    page = _ensure_page()
    dob = f"{year - age:04d}-01-01"
    res = page.evaluate(
        """(p) => {
            try {
                const ef = eval('typeof EUCF_FUNCTION !== "undefined" ? EUCF_FUNCTION : null');
                if (ef && !window.__lexHooked && typeof ef.replacePlaceholders === "function") {
                    const orig = ef.replacePlaceholders.bind(ef);
                    ef.replacePlaceholders = function(obj) {
                        window.__lastReplaceObj = obj;
                        return orig(obj);
                    };
                    window.__lexHooked = true;
                }
            } catch (e) {}
            window.__lastReplaceObj = null;
            document.querySelectorAll("[data-i18n]").forEach((el) => {
                const tpl = el.getAttribute("data-i18n");
                if (tpl) el.textContent = tpl;
            });
            const gb = window.guideBridge;
            const setVal = (name, val) => {
                const n = gb.resolveNode(name);
                if (!n) throw new Error("Missing AF node: " + name);
                n.value = val;
            };
            const prog = gb.resolveNode("progressPanel");
            const resP = gb.resolveNode("resultPanel");
            if (prog) prog.visible = true;
            if (resP) resP.visible = false;
            setVal("input_date_of_birth", p.dob);
            setVal("input_contribution_group", "0");
            setVal("input_contribution_year", String(p.year));
            setVal("input_annual_net_trade_income", String(p.nti));
            setVal("input_annual_pw_net_earning", "0");
            const sub = gb.resolveNode("submitItemNav");
            if (sub) {
                sub.enabled = true;
                sub.visible = true;
            }
            const btn = document.querySelector("#guideContainer-rootPanel-progressPanel-toolbar-submit__ button");
            if (!btn) throw new Error("Missing submitItemNav button");
            btn.click();
            const domTxt = (document.querySelector(".summary-amount-card__amount") || {}).textContent || "";
            return {replaceObj: window.__lastReplaceObj, domAmount: domTxt.trim()};
        }""",
        {"dob": dob, "nti": nti, "year": year},
    )
    ro = (res or {}).get("replaceObj") or {}
    cf = str(ro.get("calculated_field") or (res or {}).get("domAmount") or "")
    m = re.search(r"-?[0-9][0-9,]*(?:\.[0-9]+)?", cf)
    if not m:
        raise FetchError(f"{ID}: unparseable result {res!r}")
    val = float(m.group(0).replace(",", ""))
    return json.dumps({"result": res, "medisave_payable": val}).encode("utf-8")


def _parse(b):
    d = json.loads(b.decode("utf-8"))
    return {"2300": round(float(d["medisave_payable"]), 2)}


def run(case):
    nti = snap(case.get("selfEmployment", case.get("wages", 0)))
    age = max(18, min(85, int(case.get("age", 35))))
    params = {"nti": nti, "age": age, "year": 2025}
    return cached(ID, params, lambda: _fetch(params), _parse)
