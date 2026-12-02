"""Iceland: Skatturinn (RSK) 2026 PAYE income tax calculator (Reiknivel stadgreidslu). Kind js-app."""
import atexit, json, os, shlex, subprocess, sys, urllib.parse

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
from net import FetchError

ID = "IS_rsk"
URL = "https://reiknivelarws.rsk.is/StadgreidslaForm"

META = {
    "id": ID,
    "country": "IS",
    "tax": "paye_income_tax_stadgreidsla",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "ISK",
    "headings": {"1100:incomeTax,localIncomeTax": "GreiddStadgreidsla * 12 (annual PAYE national + municipal income tax)"},
    "families": [{"name": "employee_single", "income_key": "wages", "case": {"age": 40, "married": False}}],
    "range": [1200000, 24000000],
    "step": 12,
    "edges": [],
    "law_urls": ["https://www.skatturinn.is/einstaklingar/reiknivelar/reiknivel-stadgreidslu/"],
    "law_keywords": ["staðgreiðsla", "persónuafsláttur", "útsvar", "tekjuskattur"],
}

INPUTS = {
    "Laun": "round(wages / 12) (monthly gross wages, ISK)",
    "Tekjuar": "2026",
    "Launamanudur": "1 (January)",
    "LaunGreidast": "True (regular monthly salary)",
    "Hjuskaparstada": "2 if married else 1",
    "LifeyrissjodurHlutfall": "0,04 (mandatory 4% employee pension fund contribution)",
    "NytingSkattkorts": "100 (100% personal tax credit utilization)",
}

_WORKER_CODE = """
import json, sys, time, urllib.parse
from playwright.sync_api import sync_playwright

URL = "https://reiknivelarws.rsk.is/StadgreidslaForm"
last_req = [0.0]

def throttle():
    dt = time.monotonic() - last_req[0]
    if dt < 2.05:
        time.sleep(2.05 - dt)
    last_req[0] = time.monotonic()

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context()
    pg = ctx.new_page()
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in (".css", ".js", ".png", ".jpg", ".woff", "google")) else r.continue_())
    throttle()
    pg.goto(URL, wait_until="domcontentloaded", timeout=30000)
    tok = pg.input_value("input[name=__RequestVerificationToken]")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        form = json.loads(line)
        payload = dict(form, __RequestVerificationToken=tok)
        throttle()
        r = ctx.request.post(URL, max_redirects=0, form=payload, timeout=30000)
        loc = r.headers.get("location", "")
        qs = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(loc).query).items()}
        print(json.dumps({"status": r.status, "location": loc, "qs": qs}), flush=True)
    b.close()
"""

_PROC = None


def _worker():
    global _PROC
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
    return int(round(float(x) / 12.0)) * 12


def run(case):
    monthly = int(round(float(case.get("wages", 0.0)) / 12.0))
    married = bool(case.get("married", False))
    form = {
        "LaunGreidast": "True",
        "Hjuskaparstada": "2" if married else "1",
        "Tekjuar": "2026",
        "Launamanudur": "1",
        "Laun": str(monthly),
        "LifeyrissjodurHlutfall": "0,04",
        "SereignHlutfall": "0",
        "NytingSkattkorts": "100",
        "NytingSkattkortsMaka": "0",
        "UppsafnadurPersonuafslattur": "0",
        "Orlof": "0",
        "Stettarfelag": "0",
        "Annad": "0",
        "MotframlagLifeyrissjodur": "0,0",
        "OkutaekjastyrkurUtan": "0",
        "IdgjaldSlysatryggingSjomanna": "0",
    }

    def get():
        p = _worker()
        p.stdin.write(json.dumps(form) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly for IS_rsk")
        out = json.loads(line)
        if out.get("status") != 302 or "GreiddStadgreidsla" not in out.get("qs", {}):
            raise FetchError("Unexpected IS_rsk response: %s" % out.get("status"))
        return json.dumps({"url": URL, "form": form, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        qs = d["result"]["qs"]
        monthly_tax = float(qs["GreiddStadgreidsla"])
        return {"1100:incomeTax,localIncomeTax": round(monthly_tax * 12.0, 2)}

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
