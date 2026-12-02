"""Official calculator adapter: Germany BMF Faktorverfahren 2016 (eingabeformfb2016.xhtml)."""
import atexit, json, os, re, subprocess, sys

for _p in (os.path.dirname(__file__), os.path.dirname(os.path.dirname(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _base import cached
from net import FetchError

ID = "DE_bmfsteuereingabefor42"
URL = "https://www.bmf-steuerrechner.de/archiv/fb/fb2016/eingabeformfb2016.xhtml"
ZUSATZBEITRAG_2016 = "1,10"

META = {
    "id": ID,
    "country": "DE",
    "tax": "personal income tax",
    "tax_year": "2016",
    "model_year": 2016,
    "url": URL,
    "kind": "html-form",
    "currency": "EUR",
    "headings": {
        "1100": "Lohnsteuer IV / IV inkl. Faktor (BMF Faktorverfahren 2016, EUR)"
    },
    "families": [
        {"name": "married_spouse30k", "income_key": "wages", "case": {"age": 35, "married": True, "spouse": {"age": 35, "wages": 30000}}},
        {"name": "married_spouse50k", "income_key": "wages", "case": {"age": 35, "married": True, "spouse": {"age": 35, "wages": 50000}}},
    ],
    "range": [10000, 200000],
    "step": 100,
    "edges": [8652, 13669, 53665, 254446],
}

INPUTS = {
    "fb_form:in_bruttolohn_em": "wages (person 1)",
    "fb_form:in_bruttolohn_ef": "spouse wages (person 2)",
    "fb_form:in_zusatzBeiKv_em": "constant 1,10 (2016 Zusatzbeitrag)",
    "fb_form:in_zusatzBeiKv_ef": "constant 1,10 (2016 Zusatzbeitrag)",
    "fb_form:in_pv_em": "age, children (1 mit Zuschlag if childless and age > 23, else 0)",
    "fb_form:in_pv_ef": "age, children (1 mit Zuschlag if childless and age > 23, else 0)",
}

_WORKER_CODE = r"""
import json, os, re, sys
sys.path.insert(0, sys.argv[1])
from net import _wait_turn
from playwright.sync_api import sync_playwright

URL = "https://www.bmf-steuerrechner.de/archiv/fb/fb2016/eingabeformfb2016.xhtml"
HOST = "bmf-steuerrechner.de"

def _de_num(s):
    s = s.strip().replace("\u00a0", "").replace(" ", "").replace(".", "").replace(",", ".")
    return round(float(s), 2)

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)

while True:
    line = sys.stdin.readline()
    if not line:
        break
    req = json.loads(line)
    ctx = None
    try:
        ctx = browser.new_context()
        page = ctx.new_page()
        os.close(_wait_turn(HOST))
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        page.fill("[name=\"fb_form:in_bruttolohn_em\"]", req["bruttolohn_em"])
        page.fill("[name=\"fb_form:in_bruttolohn_ef\"]", req["bruttolohn_ef"])
        page.fill("[name=\"fb_form:in_zusatzBeiKv_em\"]", req["zusatz"])
        page.fill("[name=\"fb_form:in_zusatzBeiKv_ef\"]", req["zusatz"])
        page.select_option("[name=\"fb_form:in_pv_em\"]", req["pv_em"])
        page.select_option("[name=\"fb_form:in_pv_ef\"]", req["pv_ef"])
        os.close(_wait_turn(HOST))
        with page.expect_navigation(timeout=20000):
            page.click("[name=\"fb_form:income_fb\"]")
        txt = page.locator("body").inner_text()
        m_iv = re.search(r"IV\s*/\s*IV\s*\(inkl\.\s*Faktor\)\s*([0-9.\u00a0 ]+,\d{2})\s*Euro\s*([0-9.\u00a0 ]+,\d{2})\s*Euro\s*([0-9.\u00a0 ]+,\d{2})\s*Euro", txt)
        if not m_iv:
            raise RuntimeError("Result fields missing; url=" + page.url)
        p1 = _de_num(m_iv.group(1))
        p2 = _de_num(m_iv.group(2))
        total = _de_num(m_iv.group(3))
        out = {
            "p1": p1,
            "p2": p2,
            "tax_1100": total,
        }
    except Exception as e:
        out = {"error": str(e)}
    finally:
        if ctx is not None:
            try:
                ctx.close()
            except Exception:
                pass
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()

browser.close()
pw.stop()
"""

_PROC = None


def _worker():
    global _PROC
    if _PROC is None or _PROC.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
        env["PLAYWRIGHT_BROWSERS_PATH"] = f"{home}/.cache/ms-playwright"
        py = f"{home}/pw/venv/bin/python"
        calc_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _PROC = subprocess.Popen(
            [py, "-u", "-c", _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            env=env,
        )
    return _PROC


@atexit.register
def _shutdown():
    global _PROC
    if _PROC is not None and _PROC.poll() is None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            try:
                _PROC.terminate()
            except Exception:
                pass
    _PROC = None


def snap(x):
    return int(round(float(x) / 100.0) * 100)


def run(case):
    wages = float(case.get("wages", 0) or 0)
    spouse = case.get("spouse") or {}
    spouse_wages = float(spouse.get("wages", 0) or 0)
    if spouse_wages <= 0:
        spouse_wages = 30000.0
    if wages <= 0:
        wages = 1000.0

    age = int(case.get("age", 35) or 35)
    spouse_age = int(spouse.get("age", 35) or 35)
    ch = case.get("children") or []
    n_ch = len(ch) if isinstance(ch, (list, tuple)) else int(ch or 0)

    pv_em = "1" if (n_ch == 0 and age > 23) else "0"
    pv_ef = "1" if (n_ch == 0 and spouse_age > 23) else "0"

    req = {
        "bruttolohn_em": f"{wages:.2f}".replace(".", ","),
        "bruttolohn_ef": f"{spouse_wages:.2f}".replace(".", ","),
        "zusatz": ZUSATZBEITRAG_2016,
        "pv_em": pv_em,
        "pv_ef": pv_ef,
    }

    def get():
        p = _worker()
        p.stdin.write(json.dumps(req) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        out = json.loads(line)
        if out.get("error") or out.get("tax_1100") is None:
            raise FetchError(f"DE BMF Faktorverfahren failed: {out}")
        return json.dumps({"url": URL, "req": req, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": float(d["result"]["tax_1100"])}

    return cached(ID, {"req": req, "tax_year": "2016"}, get, parse, ext="json")
