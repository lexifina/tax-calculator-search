"""France: URSSAF mon-entreprise Simulateur de revenus pour expert-comptable et commissaire aux comptes. Kind js-app.

Computes annual social security contributions (Cotisations et contributions, OECD 2300)
and income tax (Impôt sur le revenu, OECD 1100) for self-employed chartered accountants
(expert-comptable et commissaire aux comptes en profession libérale, BNC) for tax year 2026.
"""
import atexit, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError

ID = "FR_monentrepexpertcom"
URL = "https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale/expert-comptable"

META = {
    "id": ID,
    "country": "FR",
    "tax": "Cotisations et contributions + Impôt sur le revenu (Expert-comptable)",
    "name": "URSSAF mon-entreprise Simulateur expert-comptable",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "case_kind": "household",
    "currency": "EUR",
    # 1100 omitted: calculator deducts 2300 before IR whereas FR model taxes selfEmployment as given (same as FR_urssafind).
    "headings": {
        "2300": "Cotisations et contributions sociales (annuel)",
    },
    "families": [
        {
            "name": "single",
            "income_key": "selfEmployment",
            "case": {
                "age": 40,
                "married": False,
                "children": [],
                "adult": {
                    "simplifiedRegime": False,
                    "businessActivity": "profession",
                    "frProfessionSelfEmploymentDistinct": True,
                    "frProfessionL6311": True,
                    "frIndependentStandardHealth": True,
                },
            },
        },
    ],
    "range": [10000, 200000],
    "step": 1000,
    "edges": [11497, 29315, 47100, 83823, 180294],
    "law_urls": ["https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale/expert-comptable"],
    "law_keywords": ["expert-comptable", "commissaire aux comptes", "profession libérale", "BNC", "CAVEC", "cotisations sociales", "impôt sur le revenu"],
}

INPUTS = {
    "Chiffre d'affaires": "selfEmployment",
}

_WORKER_CODE = r"""
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale/expert-comptable"

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

def init_page():
    page.goto(URL, timeout=45000, wait_until="networkidle")
    try:
        btn = page.get_by_role("button", name="J’ai compris")
        if btn.count() > 0:
            btn.first.click()
    except Exception:
        pass

init_page()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    ca = req.get("ca", 0.0)
    time.sleep(2.0)
    for attempt in range(2):
        try:
            inp = page.locator('input[id*="entreprise___chiffre_d"]').first
            inp.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            inp.type(str(int(round(ca))))
            page.wait_for_timeout(600)
            text = page.locator("main").inner_text()

            m_cot = re.search(r"Cotisations et contributions\s*([\d\s\u202f\xa0]+)\s*€", text)
            cot = float(re.sub(r"[^\d]", "", m_cot.group(1))) if m_cot else 0.0

            m_ir = re.search(r"Impôt sur le revenu\s*([\d\s\u202f\xa0]+)\s*€", text)
            ir = float(re.sub(r"[^\d]", "", m_ir.group(1))) if m_ir else 0.0

            print(json.dumps({"cotisations": cot, "ir": ir}), flush=True)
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
    return int(round(x / 1000.0)) * 1000


def run(case):
    se = round(float(case.get("selfEmployment", case.get("wages", 0.0))), 2)
    form = {"ca": se}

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
        cot = float(d["result"].get("cotisations", 0.0))
        ir = float(d["result"].get("ir", 0.0))
        return {
            "1100": round(ir, 2),
            "2300": round(cot, 2),
        }

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
