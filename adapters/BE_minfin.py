"""Belgium: SPF Finances Tax-Calc 2026 (Exercice d'imposition 2026 / Revenus 2025). Kind js-app."""
import atexit, json, os, subprocess, sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _base import cached
from net import FetchError

ID = "BE_minfin"
URL = "https://www.minfin.fgov.be/taxcalc2026/app/anonymous/public/calcbox/home.do"
ONSS_RATE = 0.1307

META = {
    "id": ID,
    "country": "BE",
    "tax": "pit",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "EUR",
    "headings": {
        "1100": "S O L D E (Total Solde Impôt Fédéral + Total Solde Impôt Régional + Taxe communale Bruxelles 1000 à 4,9%, Exercice 2026 / Revenus 2025, EUR)"
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "married_2c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 12]}},
    ],
    "range": [40000, 150000],
    "step": 1,
    "edges": [49840, 58376, 79496],
    "law_urls": ["https://finances.belgium.be/fr/E-services/tax-calc"],
    "law_keywords": ["impôt des personnes physiques", "quotité exemptée", "taxe communale", "frais professionnels forfaitaires"],
}

INPUTS = {
    "text_c01_c": "postal code 1000 (Brussels-City, 4.9% communal tax)",
    "text_c02_b": "age -> 01/01/(2025 - age)",
    "check_c01_h / 1001 / 1002": "married (False -> 1001=X, True -> check_c01_h + 1002=X)",
    "1030": "children (number of dependent children)",
    "1250": "wages * (1 - 0.1307) (taxable remuneration net of 13.07% employee ONSS, fiche 281.10)",
    "1286": "0,00 (précompte professionnel withheld = 0 so balance equals full tax due)",
}

_WORKER_CODE = r"""
import json, os, re, sys
sys.path.insert(0, sys.argv[1])
from net import _wait_turn
from playwright.sync_api import sync_playwright

URL = "https://www.minfin.fgov.be/taxcalc2026/app/anonymous/public/calcbox/home.do"
HOST = "www.minfin.fgov.be"

def _be_num(s):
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
        page.goto(URL, wait_until="domcontentloaded", timeout=25000)
        page.wait_for_selector("a:has-text('Français'), a:has-text('ACCÉDER À TAX-CALC')", timeout=15000)
        if page.locator("text=Français").count() > 0:
            page.locator("text=Français").first.click()
            page.wait_for_selector("text=ACCÉDER À TAX-CALC", timeout=15000)
        page.locator("text=ACCÉDER À TAX-CALC").first.click()
        page.wait_for_selector("input[name=text_c01_c]", timeout=15000)

        page.fill("input[name=text_c01_c]", req["postal"])
        page.fill("input[name=text_c02_b]", req["dob"])
        if req["married"]:
            page.check("input[name=check_c01_h]")
            page.fill("input[name=text_c02_c]", req["spouse_dob"])

        page.wait_for_timeout(120)
        page.click("#QUICK")
        page.wait_for_selector("#code", timeout=15000)

        codes = [("1002" if req["married"] else "1001", "X")]
        if req["kids"] > 0:
            codes.append(("1030", str(req["kids"])))
        codes.append(("1250", req["box_1250"]))
        codes.append(("1286", "0,00"))

        for k, v in codes:
            page.fill("#code", k)
            page.fill("#value", v)
            page.click("#addElement")
            page.wait_for_timeout(180)

        page.click('button:has-text("VALIDER LES DONNÉES")')
        page.wait_for_load_state("domcontentloaded", timeout=15000)
        page.wait_for_selector('a:has-text("Calculer votre impôt")', timeout=15000)
        page.locator('a:has-text("Calculer votre impôt")').first.click()
        page.wait_for_selector("text=DÉTAIL DU CALCUL", timeout=15000)
        page.locator("text=DÉTAIL DU CALCUL").first.click()
        page.wait_for_selector("text=Total Solde Impôt Fédéral", timeout=15000)

        txt = page.inner_text("body")
        num_re = r"(-?\d[\d\.]*,\d{2})"
        m_fed = re.search(r"Total Solde Impôt Fédéral\s+" + num_re, txt)
        m_reg = re.search(r"Total Solde Impôt Régional\s+" + num_re, txt)
        m_com = re.search(r"Taxe communale[^\n]*?" + num_re, txt)
        m_solde = re.search(r"S\s*O\s*L\s*D\s*E[^\n]*?" + num_re, txt)
        fed = _be_num(m_fed.group(1)) if m_fed else 0.0
        reg = _be_num(m_reg.group(1)) if m_reg else 0.0
        com = _be_num(m_com.group(1)) if m_com else 0.0
        solde = _be_num(m_solde.group(1)) if m_solde else round(fed + reg + com, 2)
        if solde < 0:
            solde = 0.0
        out = {"fed": fed, "reg": reg, "com": com, "solde_1100": solde}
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

_proc = None


def _shutdown():
    global _proc
    if _proc and _proc.poll() is None:
        try:
            _proc.stdin.close()
            _proc.wait(timeout=5)
        except Exception:
            try:
                _proc.terminate()
            except Exception:
                pass


def _worker():
    global _proc
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
        env["PLAYWRIGHT_BROWSERS_PATH"] = f"{home}/.cache/ms-playwright"
        _proc = subprocess.Popen(
            [f"{home}/pw/venv/bin/python", "-u", "-c", _WORKER_CODE, CALC_DIR],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env,
        )
        atexit.register(_shutdown)
    return _proc


def snap(x):
    return int(round(x))


def run(case):
    wages = float(case.get("wages", 0.0))
    age = int(case.get("age", 40))
    married = bool(case.get("married", False))
    rk = case.get("children", [])
    kids = len(rk) if isinstance(rk, (list, tuple)) else int(rk or 0)
    net_w = round(wages * (1.0 - ONSS_RATE), 2)
    req = {
        "postal": "1000",
        "dob": f"01/01/{2025 - age}",
        "spouse_dob": f"01/01/{2025 - age}",
        "married": married,
        "kids": kids,
        "box_1250": f"{net_w:.2f}".replace(".", ","),
    }

    def get():
        p = _worker()
        p.stdin.write(json.dumps(req) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        out = json.loads(line)
        if out.get("error") or out.get("solde_1100") is None:
            raise FetchError(f"BE Tax-Calc failed: {out}")
        return json.dumps({"url": URL, "req": req, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": float(d["result"]["solde_1100"])}

    return cached(ID, {"req": req, "tax_year": "2025"}, get, parse, ext="json")
