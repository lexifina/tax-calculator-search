"""Macao SAR: DSF Simulacao do Calculo - Imposto Profissional (Salaries Tax, 2026). Kind js-app."""
import atexit, json, os, re, shlex, subprocess, sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
from net import fetch, FetchError

ID = "CN-MO_dsf"
URL = "https://www.dsf.gov.mo/pt/tax/tax_download/calculation?mode=OccupationalTax"

META = {
    "id": ID,
    "country": "CN-MO",
    "tax": "salaries_tax_imposto_profissional",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "MOP",
    "headings": {"1100": "Imposto a Pagar (annual Salaries Tax after statutory budget deduction, MOP)"},
    "families": [
        {"name": "employee_single", "income_key": "wages", "case": {"age": 40, "married": False}},
        {"name": "employee_senior", "income_key": "wages", "case": {"age": 66, "married": False}},
    ],
    "range": [120000, 1200000],
    "step": 1,
    "edges": [192000, 264000],
    "law_urls": ["https://www.dsf.gov.mo/pt/tax/tax_introduction/salaries_tax"],
    "law_keywords": ["Imposto Profissional", "Rendimento colectável", "Imposto a Pagar"],
}

INPUTS = {
    "ano": "2026",
    "periodo": "Anual",
    "categoriaIdade": "normal (<65), older (==65), oldest (>65)",
    "beneficioQuadros": "false (No special talent regime preference)",
    "rendimentoTotal": "round(wages) (annual gross employment income, MOP)",
    "materiaNaoColetavel": "0",
}

_WORKER_CODE = """
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://www.dsf.gov.mo/pt/tax/tax_download/calculation?mode=OccupationalTax"

def parse_num(s):
    s = re.sub(r"[^0-9.-]", "", s or "")
    return float(s) if s else 0.0

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context()
    pg = ctx.new_page()
    pg.route("**/*", lambda r: r.abort() if (
        any(x in r.request.url for x in (".css", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".ico", "_rsc=", "google", "youtube", "wechat"))
    ) else r.continue_())
    pg.goto(URL, wait_until="networkidle", timeout=35000)
    pg.get_by_text("Anual", exact=True).click()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        age_id = req["categoriaIdade"]
        gross = int(req["rendimentoTotal"])
        pg.locator("#" + age_id).click()
        pg.locator("#false").click()
        inputs = pg.locator("main input[type=text]")
        inputs.nth(0).fill("")
        inputs.nth(1).fill("0")
        inputs.nth(0).fill(str(gross))
        pg.keyboard.press("Tab")
        exp_col = round(gross * 0.75, 2)
        out = {}
        for _ in range(30):
            time.sleep(0.05)
            lines = [l.strip() for l in pg.locator("main").inner_text().splitlines() if l.strip()]
            kv = {}
            for i, l in enumerate(lines[:-1]):
                if l.endswith("：") or l.endswith(":"):
                    kv[l] = lines[i + 1]
            col_s = next((v for k, v in kv.items() if "colectável" in k or "coletável" in k and "Total" not in k and "Matéria" not in k), None)
            pay_s = next((v for k, v in kv.items() if "Imposto a Pagar" in k), None)
            imp_s = next((v for k, v in kv.items() if k.startswith("Imposto（") or k.startswith("Imposto(")), None)
            ded_s = next((v for k, v in kv.items() if "Benefício" in k), None)
            if col_s is not None and pay_s is not None and abs(parse_num(col_s) - exp_col) < 1.0:
                out = {
                    "rendimentoColectavel": parse_num(col_s),
                    "impostoBruto": parse_num(imp_s),
                    "beneficioDeducao": parse_num(ded_s),
                    "impostoAPagar": parse_num(pay_s),
                }
                break
        print(json.dumps(out), flush=True)
    b.close()
"""

_PROC = None
_GATE_OK = False


def _worker():
    global _PROC, _GATE_OK
    if not _GATE_OK:
        fetch(URL)
        _GATE_OK = True
    if _PROC is None or _PROC.poll() is not None:
        cmd = "source ~/pw/env.sh && exec ~/pw/venv/bin/python -u -c " + shlex.quote(_WORKER_CODE)
        _PROC = subprocess.Popen(
            ["bash", "-lc", cmd],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
    return _PROC


@atexit.register
def _cleanup():
    global _PROC
    if _PROC is not None and _PROC.poll() is None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            _PROC.terminate()


def snap(x):
    return int(round(float(x)))


def run(case):
    gross = snap(case.get("wages", 0.0))
    age = int(case.get("age", 40) or 40)
    age_cat = "normal" if age < 65 else ("older" if age == 65 else "oldest")
    form = {
        "ano": "2026",
        "periodo": "Anual",
        "categoriaIdade": age_cat,
        "beneficioQuadros": "false",
        "rendimentoTotal": gross,
        "materiaNaoColetavel": 0,
    }

    def get():
        proc = _worker()
        proc.stdin.write(json.dumps(form) + "\n")
        proc.stdin.flush()
        resp = proc.stdout.readline()
        if not resp:
            raise FetchError("CN-MO_dsf Playwright worker returned empty line")
        out = json.loads(resp)
        if "impostoAPagar" not in out:
            raise FetchError("CN-MO_dsf missing impostoAPagar: %s" % resp.strip())
        return json.dumps({"url": URL, "form": form, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": round(float(d["result"]["impostoAPagar"]), 2)}

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
