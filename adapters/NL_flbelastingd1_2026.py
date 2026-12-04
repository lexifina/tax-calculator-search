"""Netherlands: Belastingdienst Motorrijtuigenbelasting (MRB) berekenen. Kind js-app.
case_kind vehicle (OECD 5200).

Computes annual motor vehicle tax (motorrijtuigenbelasting, Wet op de motorrijtuigenbelasting 1994
and Provinciewet art. 222 provinciale opcenten) for passenger cars.
The calculator displays the tax per 3-month quarter (tijdvak van 3 maanden); the adapter returns
the annualized amount (4 * quarterly tax) under OECD 5200.
"""
import atexit, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

ID = "NL_flbelastingd1_2026"
URL = "https://www.belastingdienst.nl/wps/wcm/connect/nl/auto-en-vervoer/content/hulpmiddel-motorrijtuigenbelasting-berekenen"

META = {
    "id": ID,
    "country": "NL",
    "name": "Belastingdienst Motorrijtuigenbelasting (MRB) berekenen",
    "tax": "Motorrijtuigenbelasting (MRB, jaarlijks)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "case_kind": "vehicle",
    "currency": "EUR",
    "headings": {
        "5200": "Motorrijtuigenbelasting (MRB, jaarlijks)",
    },
    "families": [
        {
            "name": "petrol_passenger",
            "income_key": "massKg",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "region": "UT",
            },
        },
    ],
    "range": [700, 2400],
    "step": 100,
    "edges": [750, 850, 950, 1050, 1150, 1250, 1350, 1450],
    "law_urls": ["https://wetten.overheid.nl/BWBR0006324/"],
    "law_keywords": ["Wet op de motorrijtuigenbelasting 1994", "motorrijtuigenbelasting", "tijdvak", "provinciale opcenten"],
}

INPUTS = {
    "massKg": "massKg (assets[].massKg, lead dimension)",
    "fuel": "fuel (petrol / benzine)",
    "region": "household.region (province, default UT)",
    "vehicleKind": "vehicleKind (car / personenauto)",
}

_WORKER_CODE = r"""
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://www.belastingdienst.nl/wps/wcm/connect/nl/auto-en-vervoer/content/hulpmiddel-motorrijtuigenbelasting-berekenen"

pw = None
browser = None
page = None
weight_brackets = []

def init_page():
    global pw, browser, page, weight_brackets
    if browser:
        try:
            browser.close()
        except Exception:
            pass
    if pw:
        try:
            pw.stop()
        except Exception:
            pass
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    
    page.click("label[for=\"V1-1_mrb_True\"]")
    page.wait_for_timeout(300)
    page.select_option("#V1-2_mrb", "1")
    page.wait_for_timeout(300)
    page.click("label[for=\"V1-16_mrb_False\"]")
    page.wait_for_timeout(300)
    page.select_option("#V1-5_mrb", "UT")
    page.wait_for_timeout(300)
    page.select_option("#V1-7_mrb", "1")
    page.wait_for_timeout(500)
    
    opts = page.eval_on_selector_all("#V1-9_mrb option", "elements => elements.map(e => ({value: e.value, text: e.innerText}))")
    weight_brackets = []
    for opt in opts:
        m = re.search(r"(\d+)\s+t/m\s+(\d+)", opt["text"])
        if m:
            weight_brackets.append((int(m.group(1)), int(m.group(2)), opt["value"]))

init_page()

while True:
    line = sys.stdin.readline()
    if not line:
        break
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    mass = req.get("massKg", 1200)
    
    for attempt in range(2):
        try:
            # find matching bracket
            matched_val = None
            for low, high, opt_val in weight_brackets:
                if low <= mass <= high:
                    matched_val = opt_val
                    break
            if not matched_val and weight_brackets:
                if mass < weight_brackets[0][0]:
                    matched_val = weight_brackets[0][2]
                else:
                    matched_val = weight_brackets[-1][2]
            
            page.select_option("#V1-9_mrb", matched_val)
            page.wait_for_timeout(100)
            page.click("#butResults_mrb")
            page.wait_for_selector("#divResultTxt_mrb", timeout=5000)
            res_text = page.locator("#divResultTxt_mrb").inner_text()
            m_tax = re.search(r"€\s*([\d\.]+)", res_text)
            quarterly = float(m_tax.group(1).replace(".", "")) if m_tax else 0.0
            annual = quarterly * 4.0
            
            # Prepare for next run
            page.click("#butWijzig_mrb")
            page.wait_for_selector("#V1-9_mrb", timeout=5000)
            
            print(json.dumps({"quarterly": quarterly, "annual": annual}), flush=True)
            break
        except Exception as e:
            if attempt == 0:
                init_page()
            else:
                print(json.dumps({"error": str(e)}), flush=True)
                break
"""

_proc = None

def _worker():
    global _proc
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
        env["PLAYWRIGHT_BROWSERS_PATH"] = f"{home}/.cache/ms-playwright"
        _proc = subprocess.Popen(
            [f"{home}/pw/venv/bin/python", "-u", "-c", _WORKER_CODE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        atexit.register(lambda: _proc and _proc.poll() is None and _proc.terminate())
    return _proc


def snap(x):
    return int(round(x))


def run(case):
    mass = snap(case.get("massKg", 1100)) + 100  # eigen massa -> massa rijklaar
    form = {"massKg": mass}

    def get():
        p = _worker()
        p.stdin.write(json.dumps(form) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        res = json.loads(line)
        if "error" in res:
            raise FetchError(f"Worker error: {res['error']}")
        return json.dumps({"url": URL, "form": form, "result": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        annual = float(d["result"].get("annual", 0.0))
        return {
            "5200": round(annual, 2),
        }

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
