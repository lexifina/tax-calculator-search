"""Official calculator adapter: DE_flbmfsteuerr0 — BMF Lohnsteuerrechner 2025 (PIT + Soli).
Official URL: https://www.bmf-steuerrechner.de/bl/bl2025/eingabeformbl2025.xhtml
Entry portal: https://www.bmf-steuerrechner.de/
"""
import atexit, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError

ID = "DE_flbmfsteuerr0"
URL = "https://www.bmf-steuerrechner.de/bl/bl2025/eingabeformbl2025.xhtml"
ZUSATZBEITRAG_2025 = "2,50"  # BMG Bekanntmachung GKV-Zusatzbeitragssatz 2025 (2.5%)

META = {
    "id": ID,
    "country": "DE",
    "tax": "BMF Lohnsteuerrechner 2025 (Lohnsteuer + Solidaritätszuschlag)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "html-form",
    "currency": "EUR",
    "headings": {
        "1100": "Lohnsteuer + Solidaritätszuschlag (BMF Lohnsteuerrechner 2025, EUR)"
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
    ],
    "range": [12000, 200000],
    "step": 100,
}

INPUTS = {
    "bl_form:in_bruttolohn": "wages",
    "bl_form:in_geburtsjahr": "age (2025 - age)",
    "bl_form:in_steuerklasse": "married, children (3 married single earner, 2 single parent, 1 single)",
    "bl_form:in_kinderfrei": "children (count as 1.0 per child)",
    "bl_form:in_kirchensteuer": "constant WAHL (keine Kirchensteuer)",
    "bl_form:in_lohnart": "constant 1 (Jahr)",
    "bl_form:in_rentenvers": "constant 0 (gesetzliche RV)",
    "bl_form:in_kv": "constant 0 (gesetzliche KV)",
    "bl_form:in_zusatzBeiKv": "constant 2,50 (2025 durchschnittlicher Zusatzbeitragssatz)",
    "bl_form:in_pv": "age, children (1 mit Zuschlag if childless and age > 23, else 0)",
    "bl_form:in_pva": "children (0: 0-1, 1: 2, 2: 3, 3: 4, 4: 5+)",
}

_WORKER_CODE = r"""
import json, os, re, sys
sys.path.insert(0, sys.argv[1])
from net import _wait_turn
from playwright.sync_api import sync_playwright

URL = "https://www.bmf-steuerrechner.de/bl/bl2025/eingabeformbl2025.xhtml"
HOST = "www.bmf-steuerrechner.de"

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
        page.goto(URL, wait_until="networkidle", timeout=30000)
        page.fill("[name=\"bl_form:in_geburtsjahr\"]", req["geburtsjahr"])
        page.select_option("[name=\"bl_form:in_steuerklasse\"]", req["steuerklasse"])
        page.wait_for_timeout(250)
        if req["kinderfrei"] != "0.0":
            page.select_option("[name=\"bl_form:in_kinderfrei\"]", req["kinderfrei"])
            page.wait_for_timeout(200)
        page.select_option("[name=\"bl_form:in_kirchensteuer\"]", "WAHL")
        page.select_option("[name=\"bl_form:in_lohnart\"]", "1")
        page.fill("[name=\"bl_form:in_bruttolohn\"]", req["bruttolohn"])
        page.fill("[name=\"bl_form:in_zusatzBeiKv\"]", req["zusatz"])
        page.select_option("[name=\"bl_form:in_pv\"]", req["pv"])
        page.wait_for_timeout(250)
        if req["pv"] == "0" and req["pva"] != "0":
            page.select_option("[name=\"bl_form:in_pva\"]", req["pva"])
            page.wait_for_timeout(200)
        page.wait_for_load_state("networkidle", timeout=15000)
        os.close(_wait_turn(HOST))
        with page.expect_response(lambda r: "eingabeformbl2025" in r.url and r.request.method == "POST", timeout=20000):
            page.click("[name=\"bl_form:income_bl\"]")
        page.locator("text=Die Lohnsteuer beträgt:").wait_for(timeout=15000)
        txt = page.locator("body").inner_text()
        m_lst = re.search(r"Die Lohnsteuer beträgt:\s*([0-9.\u00a0 ]+,\d{2})\s*Euro", txt)
        m_soli = re.search(r"Der Solidaritätszuschlag beträgt:\s*([0-9.\u00a0 ]+,\d{2})\s*Euro", txt)
        if not m_lst or not m_soli:
            raise RuntimeError("Result fields missing; url=" + page.url)
        lst = _de_num(m_lst.group(1))
        soli = _de_num(m_soli.group(1))
        out = {
            "lohnsteuer": lst,
            "soli": soli,
            "tax_1100": round(lst + soli, 2),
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
            _PROC.wait(timeout=3)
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
    age = int(case.get("age", 35) or 35)
    married = bool(case.get("married", False))
    ch = case.get("children") or []
    n_ch = len(ch) if isinstance(ch, (list, tuple)) else int(ch or 0)

    if married:
        stkl = "3"
    elif n_ch > 0:
        stkl = "2"
    else:
        stkl = "1"

    kfb = min(float(n_ch), 9.5)
    pv = "1" if (n_ch == 0 and age > 23) else "0"
    pva = str(min(max(n_ch - 1, 0), 4))

    req = {
        "geburtsjahr": str(2025 - age),
        "steuerklasse": stkl,
        "kinderfrei": f"{kfb:.1f}",
        "bruttolohn": f"{wages:.2f}".replace(".", ","),
        "zusatz": ZUSATZBEITRAG_2025,
        "pv": pv,
        "pva": pva,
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
            raise FetchError(f"DE BMF Lohnsteuerrechner 2025 failed: {out}")
        return json.dumps({"url": URL, "req": req, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": float(d["result"]["tax_1100"])}

    return cached(ID, {"req": req, "tax_year": "2025"}, get, parse, ext="json")
