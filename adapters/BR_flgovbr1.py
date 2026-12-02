"""Brazil: gov.br service Calcular aliquota efetiva do imposto de renda -> Receita Federal Simulador IRPF/IRRF (Calculo Mensal 2026). Kind js-app."""
import atexit, json, os, subprocess, sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _base import cached
from net import FetchError

ID = "BR_flgovbr1"
SERVICE_URL = "https://www.gov.br/pt-br/servicos/calcular-aliquota-efetiva-do-imposto-de-renda"
SIM_URL = "https://www27.receita.fazenda.gov.br/simulador-irpf/"

META = {
    "id": ID,
    "country": "BR",
    "tax": "IRRF / IRPF (Calculo Mensal 2026, Lei 15.270/2025)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": SERVICE_URL,
    "kind": "js-app",
    "currency": "BRL",
    "headings": {
        "1100": "12x monthly 4. Imposto (Calculo Mensal, Ano-calendario 2026, BRL)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40}},
        {"name": "single_4c", "income_key": "wages", "case": {"age": 40, "children": [4, 7, 10, 13]}},
    ],
    "range": [24000, 240000],
    "step": 1200,
    "edges": [29146, 60000, 88200],
}

INPUTS = {
    "anoCalendario": "2026 (Calculo Mensal, Lei 15.270/2025)",
    "rendTributaveis": "(wages + pension) / 12 (monthly taxable income, BRL)",
    "prevOficial": "2026 monthly employee INSS on wages / 12 (Portaria MPS/MF 13/2026: 7.5%-14% up to R$ 8,475.55)",
    "dependente": "children (number of dependents, R$ 189.59/month each vs R$ 607.20 simplified discount)",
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
page.locator("#mat-tab-content-0-0 mat-select").first.click()
page.wait_for_timeout(150)
page.locator("mat-option", has_text="2026").click()
page.wait_for_timeout(200)
page.locator("#mat-expansion-panel-header-0").click()
page.wait_for_timeout(150)

for line in sys.stdin:
    req = json.loads(line)
    page.locator("#mat-tab-content-0-0 button", has_text="Limpar").click()
    page.wait_for_timeout(80)
    if req.get("prev_mensal_centavos", 0) > 0:
        prev = page.locator("#mat-tab-content-0-0 input[formcontrolname=\"prevOficial\"]")
        prev.click()
        prev.type(str(req["prev_mensal_centavos"]))
        prev.press("Tab")
    if req["dependente"] > 0:
        dep = page.locator("#mat-tab-content-0-0 input[formcontrolname=\"dependente\"]")
        dep.click()
        dep.press("Control+A")
        dep.press("Backspace")
        dep.type(str(req["dependente"]))
        dep.press("Tab")
    if req["centavos_mensal"] > 0:
        inp = page.locator("#mat-tab-content-0-0 input[formcontrolname=\"rendTributaveis\"]")
        inp.click()
        inp.type(str(req["centavos_mensal"]))
        inp.press("Tab")
    page.wait_for_timeout(80)
    txt = page.locator("#mat-tab-content-0-0").inner_text()
    m_tax = re.search(r"4\.\s*Imposto\s*([\d\.,]+)", txt)
    m_ded = re.search(r"2\.\s*Dedu..es\s*([\d\.,]+)", txt)
    m_bas = re.search(r"3\.\s*Base de c.lculo\s*\(1\s*-\s*2\)\s*([\d\.,]+)", txt)
    sys.stdout.write(json.dumps({
        "imposto_mensal": m_tax.group(1) if m_tax else None,
        "deducoes_mensal": m_ded.group(1) if m_ded else None,
        "base_calculo_mensal": m_bas.group(1) if m_bas else None,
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
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        atexit.register(lambda: _proc and _proc.poll() is None and _proc.terminate())
    return _proc


def _brl(s):
    return round(float(s.replace(".", "").replace(",", ".")), 2)


def snap(x):
    return int(round(x / 12.0)) * 12


def _inss26_mensal_centavos(wages_annual):
    m = min(int(round((wages_annual / 12.0) * 100)), 847555)
    if m <= 0:
        return 0
    bands = ((0, 750), (162100, 900), (290284, 1200), (435427, 1400))
    ticks = 0
    for i, (lo, rate) in enumerate(bands):
        hi = bands[i + 1][0] if i + 1 < len(bands) else 847555
        if m > lo:
            ticks += (min(m, hi) - lo) * rate
    return (ticks + 5000) // 10000


def run(case):
    wages_annual = float(case.get("wages", 0.0))
    inc_annual = round(wages_annual + float(case.get("pension", 0.0)), 2)
    centavos_mensal = int(round((inc_annual / 12.0) * 100))
    prev_mensal_centavos = _inss26_mensal_centavos(wages_annual)
    rk = case.get("children", [])
    kids = len(rk) if isinstance(rk, (list, tuple)) else int(rk or 0)
    form = {
        "anoCalendario": "2026",
        "centavos_mensal": centavos_mensal,
        "prev_mensal_centavos": prev_mensal_centavos,
        "dependente": kids,
    }

    def get():
        p = _worker()
        p.stdin.write(json.dumps(form) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        out = json.loads(line)
        if out.get("imposto_mensal") is None:
            raise FetchError("missing 4. Imposto from Receita Federal monthly simulator")
        return json.dumps({"service_url": SERVICE_URL, "sim_url": SIM_URL, "form": form, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": round(_brl(d["result"]["imposto_mensal"]) * 12.0, 2)}

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
