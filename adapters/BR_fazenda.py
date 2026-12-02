"""Brazil: Receita Federal Simulador de aliquotas efetivas IRPF (Anual, Exercicio 2026 / Ano-calendario 2025). Kind js-app."""
import atexit, json, os, subprocess, sys
ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _base import cached
from net import FetchError

ID = "BR_fazenda"
URL = "https://www27.receita.fazenda.gov.br/simulador-irpf/"
META = {
    "id": ID, "country": "BR", "tax": "pit", "tax_year": "2025",
    "model_year": 2025, "url": URL, "kind": "js-app", "currency": "BRL",
    "headings": {"1100": "6. Imposto devido (4 - 5) (Calculo Anual, Exercicio 2026 / Ano-calendario 2025, BRL)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "single_2c", "income_key": "wages", "case": {"age": 40, "children": [8, 12]}},
    ],
    "range": [20000, 240000], "step": 1, "edges": [28467, 33920, 45013, 55976],
    "law_urls": [], "law_keywords": ["imposto sobre a renda", "tabela progressiva anual", "dependente"],
}
INPUTS = {
    "exercicio": "2026 (DIRPF Exercicio 2026 = Ano-calendario 2025)",
    "rendTributaveis": "wages + pension (annual taxable income, BRL)",
    "dependente": "children (number of dependents)",
}

_WORKER_CODE = r"""
import json, re, sys
sys.path.insert(0, sys.argv[1])
from net import fetch
from playwright.sync_api import sync_playwright

URL = "https://www27.receita.fazenda.gov.br/simulador-irpf/"
mem = {}
def get_asset(u):
    if u not in mem:
        mem[u] = fetch(u)
    return mem[u]

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

def handle(route):
    u = route.request.url
    if u.endswith((".css", ".jpg", ".png", ".ico", ".woff2", ".ttf")):
        route.fulfill(status=200, body=b"", content_type="text/plain")
    elif u.startswith("https://www27.receita.fazenda.gov.br/"):
        st, body = get_asset(u)
        ct = "application/json" if "/api/" in u else ("application/javascript" if u.endswith(".js") else "text/html; charset=utf-8")
        route.fulfill(status=st, body=body, content_type=ct)
    else:
        route.abort()

page.route("**/*", handle)
page.goto(URL, wait_until="networkidle")
page.click("#mat-tab-label-0-1")
page.wait_for_timeout(200)
page.locator("#mat-tab-content-0-1 mat-select").click()
page.wait_for_timeout(150)
page.locator("mat-option", has_text="2026").click()
page.wait_for_timeout(250)
page.locator("#mat-expansion-panel-header-1").click()
page.wait_for_timeout(150)

for line in sys.stdin:
    req = json.loads(line)
    page.locator("#mat-tab-content-0-1 button", has_text="Limpar").click()
    page.wait_for_timeout(80)
    if req["dependente"] > 0:
        dep = page.locator("#mat-tab-content-0-1 input[formcontrolname=\"dependente\"]")
        dep.click()
        dep.press("Control+A")
        dep.press("Backspace")
        dep.type(str(req["dependente"]))
        dep.press("Tab")
    if req["centavos"] > 0:
        inp = page.locator("#mat-tab-content-0-1 input[formcontrolname=\"rendTributaveis\"]")
        inp.click()
        inp.type(str(req["centavos"]))
        inp.press("Tab")
    page.wait_for_timeout(80)
    txt = page.locator("#mat-tab-content-0-1").inner_text()
    m_tax = re.search(r"6\.\s*Imposto devido\s*\(4\s*-\s*5\)\s*([\d\.,]+)", txt)
    m_ded = re.search(r"2\.\s*Dedu..es\s*([\d\.,]+)", txt)
    m_bas = re.search(r"3\.\s*Base de c.lculo\s*\(1\s*-\s*2\)\s*([\d\.,]+)", txt)
    sys.stdout.write(json.dumps({
        "imposto_devido": m_tax.group(1) if m_tax else None,
        "deducoes": m_ded.group(1) if m_ded else None,
        "base_calculo": m_bas.group(1) if m_bas else None,
    }) + "\n")
    sys.stdout.flush()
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
            [f"{home}/pw/venv/bin/python", "-u", "-c", _WORKER_CODE, CALC_DIR],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env,
        )
        atexit.register(lambda: _proc and _proc.poll() is None and _proc.terminate())
    return _proc


def _brl(s):
    return round(float(s.replace(".", "").replace(",", ".")), 2)


def snap(x):
    return int(round(x))


def run(case):
    inc = round(float(case.get("wages", 0.0)) + float(case.get("pension", 0.0)), 2)
    rk = case.get("children", [])
    kids = len(rk) if isinstance(rk, (list, tuple)) else int(rk or 0)
    form = {"exercicio": "2026", "centavos": int(round(inc * 100)), "dependente": kids}
    def get():
        p = _worker()
        p.stdin.write(json.dumps(form) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        out = json.loads(line)
        if not out.get("imposto_devido"):
            raise FetchError("missing Imposto devido from Receita Federal simulator")
        return json.dumps({"url": URL, "form": form, "result": out}, indent=2).encode("utf-8")
    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": _brl(d["result"]["imposto_devido"])}
    return cached(ID, {"form": form, "tax_year": "2025"}, get, parse, ext="json")
