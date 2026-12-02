"""France: URSSAF mon-entreprise Simulateur de revenus pour profession libérale. Kind js-app.

Computes annual social security contributions (Cotisations et contributions, OECD 2300)
and income tax (Impôt sur le revenu, OECD 1100) for self-employed professionals (professions libérales en BNC)
for tax year 2026.
"""
import atexit, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

ID = "FR_monentrepprofession"
URL = "https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale"

CFP_EUR = 120.0   # R1: 0.25 % x PASS 2026 (48 060 EUR), rounded as the page rounds

META = {
    "id": ID,
    "country": "FR",
    "tax": "Cotisations et contributions + Impôt sur le revenu (Profession libérale)",
    "name": "URSSAF mon-entreprise Simulateur profession libérale",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "EUR",
    # R1 30 Nov: only the contributions are compared. 1100: the calculator taxes the profit after its deductible contributions
    # (CGI art. 93, 154 bis); the model taxes selfEmployment as given (NOTES model_gap). 2300 excludes the CFP (contribution a la
    # formation professionnelle of a liberal profession, 0.25 % of the PASS 48 060 = 120 EUR, OECD 3000-type levy, no model head);
    # the page shows only the total, so CFP_EUR is taken off it.
    "headings": {
        "2300": "Cotisations et contributions sociales (annuel) - CFP 120 EUR",
    },
    "families": [
        {"name": "single", "income_key": "selfEmployment", "case": {"age": 40, "married": False, "children": [], "adult": {"simplifiedRegime": False, "businessActivity": "profession", "frProfessionSelfEmploymentDistinct": True, "frProfessionL6311": True, "frIndependentStandardHealth": True}}},
    ],
    "range": [10000, 200000],
    "step": 1000,
    "edges": [11497, 29315, 47100, 83823, 180294],
    "law_urls": ["https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale"],
    "law_keywords": ["profession libérale", "BNC", "cotisations sociales", "impôt sur le revenu"],
}

INPUTS = {
    "Chiffre d'affaires": "selfEmployment",
}

_WORKER_CODE = r"""
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale"

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

def init_page():
    page.goto(URL, timeout=45000, wait_until="networkidle")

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
            inp = page.locator('input[id*="entreprise___chiffre_d"]')
            inp.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            inp.type(str(int(round(ca))))
            page.wait_for_timeout(500)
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
            "2300": round(cot - CFP_EUR, 2) if cot > 0 else 0.0,
        }

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
