"""Angola: Administração Geral Tributária (AGT) Simulador IRT Grupo A (Conta de Outrem). Kind js-app.

Computes monthly IRT (Imposto sobre o Rendimento do Trabalho, OECD 1100) and INSS employee social security
(Segurança Social 3%, OECD 2100) on employment remuneration according to Código do IRT (Lei n.º 28/20 as amended).
"""
import atexit, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

ID = "AO_flquiosqueag1"
URL = "https://quiosqueagt.minfin.gov.ao/simulador"

META = {
    "id": ID,
    "country": "AO",
    "tax": "Imposto sobre o Rendimento do Trabalho (IRT) - Grupo A",
    "name": "Administração Geral Tributária (AGT) Simulador IRT Grupo A",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "AOA",
    "headings": {
        "1100": "Imposto a Pagar (IRT Grupo A, annual = 12 * mensal)",
        "2100": "Segurança Social (INSS 3% trabalhador, annual = 12 * mensal)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
    ],
    "range": [600000, 36000000],
    "step": 12000,
    "edges": [1200000, 1800000, 2400000, 3600000, 6000000, 12000000, 24000000],
    "law_urls": ["https://agt.minfin.gov.ao/"],
    "law_keywords": ["Lei n.º 28/20", "Código do IRT", "Grupo A", "Segurança Social", "INSS"],
}

INPUTS = {
    "Salário Base Mensal": "wages / 12",
    "Grupo de Tributação": "Grupo A (Conta de Outrem)",
    "Sector": "Empresarial Público e Privado",
}

_WORKER_CODE = r"""
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://quiosqueagt.minfin.gov.ao/simulador"

def parse_num(s):
    if not s:
        return 0.0
    clean = re.sub(r"[^\d.]", "", s.replace(",", ""))
    return float(clean) if clean else 0.0

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

def init_page():
    page.goto(URL, timeout=45000, wait_until="networkidle")
    page.click('button:has-text("IRT")')
    page.wait_for_timeout(500)
    page.click('text="Grupo A"')
    page.wait_for_timeout(500)

init_page()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    monthly = req.get("salario_base_mensal", 0.0)
    if monthly <= 0.0:
        print(json.dumps({"irt_mensal": 0.0, "ss_mensal": 0.0}), flush=True)
        continue

    # politeness delay
    time.sleep(2.0)

    success = False
    for attempt in range(2):
        try:
            page.locator('select.form-control').select_option(label='Empresarial Público e Privado')
            inp = page.locator('input.form-control')
            inp.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            inp.type(str(int(round(monthly * 100))))
            page.click('button:has-text("Simular")')
            page.wait_for_selector('text=Imposto a Pagar', timeout=7000)

            body = page.locator('body').inner_text()
            lines = [l.strip() for l in body.split('\n') if l.strip()]
            irt_val = 0.0
            ss_val = 0.0
            for i, l in enumerate(lines):
                if l == 'Imposto a Pagar' and i + 1 < len(lines):
                    irt_val = parse_num(lines[i+1])
                if 'Segurança Social' in l and i + 1 < len(lines):
                    ss_val = parse_num(lines[i+1])

            print(json.dumps({"irt_mensal": irt_val, "ss_mensal": ss_val}), flush=True)
            success = True
            try:
                page.click('button:has-text("Limpar")', timeout=2000)
                page.wait_for_timeout(200)
            except Exception:
                pass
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
    return int(round(x / 12000.0)) * 12000


def run(case):
    wages = round(float(case.get("wages", 0.0)), 2)
    monthly = round(wages / 12.0, 2)
    form = {"salario_base_mensal": monthly, "grupo": "A", "sector": "Empresarial Público e Privado"}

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
        irt_m = float(d["result"].get("irt_mensal", 0.0))
        ss_m = float(d["result"].get("ss_mensal", 0.0))
        return {
            "1100": round(irt_m * 12.0, 2),
            "2100": round(ss_m * 12.0, 2),
        }

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
