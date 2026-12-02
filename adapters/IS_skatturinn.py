"""Iceland: Skatturinn (RSK) 2026 Motor Vehicle Tax (Bifreiðagjald) calculator.
case_kind vehicle (OECD 5200).
Calculates Iceland's semi-annual motor vehicle tax (bifreiðagjald) under Lög um bifreiðagjald nr. 39/1988."""
import atexit, json, os, shlex, subprocess, sys, urllib.parse

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
from net import FetchError

ID = "IS_skatturinn"
URL = "https://reiknivelarws.rsk.is/BifreidagjoldForm"

META = {
    "id": ID,
    "country": "IS",
    "tax": "Iceland motor vehicle tax (bifreiðagjald), Skatturinn",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://www.skatturinn.is/einstaklingar/skattar-og-gjold/bifreidagjald/",
    "kind": "js-app",
    "case_kind": "vehicle",
    "currency": "ISK",
    "headings": {"5200": "Bifreiðagjald (semi-annual motor vehicle tax period rate, ISK)"},
    "families": [
        {
            "name": "passenger_wltp",
            "income_key": "co2GKm",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "engineCcm": 1600,
                "massKg": 1500,
                "fuel": "petrol",
                "firstRegYear": 2021,
                "heldTo": "2026-06-30"
            },
            "range": [50, 300],
            "step": 10,
            "edges": [120, 200, 250]
        },
        {
            "name": "heavy_mass",
            "income_key": "massKg",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "firstRegYear": 2021,
                "heldTo": "2026-06-30"
            },
            "range": [3500, 10000],
            "step": 500,
            "edges": [3500, 5000, 8000]
        }
    ],
    "range": [50, 300],
    "step": 10,
    "edges": [120, 200, 250],
    "law_urls": ["https://www.skatturinn.is/einstaklingar/skattar-og-gjold/bifreidagjald/"],
    "law_keywords": ["Lög um bifreiðagjald", "bifreiðagjald", "losun", "eiginþyngd"]
}

INPUTS = {
    "Ar": "2026",
    "Gjaldtimabil": "False (semi-annual period 1. janúar - 30. júní, matching model heldTo 2026-06-30)",
    "Eiginthyngd": "massKg (assets[].massKg)",
    "WLTP": "co2GKm (assets[].co2GKm)"
}

_WORKER_CODE = """
import json, sys, time, urllib.parse
from playwright.sync_api import sync_playwright

URL = "https://reiknivelarws.rsk.is/BifreidagjoldForm"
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
            text=True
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
    return int(round(x))


def run(case):
    mass = snap(case.get("massKg", 1500))
    co2 = snap(case.get("co2GKm", 0))
    form = {
        "Forsendur": "true",
        "Ar": "2026",
        "Gjaldtimabil": "False",
        "Eiginthyngd": str(mass),
        "NEDC": "",
        "WLTP": str(co2) if co2 > 0 else ""
    }

    def get():
        p = _worker()
        p.stdin.write(json.dumps(form) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly for IS_skatturinn")
        out = json.loads(line)
        if out.get("status") != 302 or "Bifreidagjold" not in out.get("qs", {}):
            raise FetchError("Unexpected IS_skatturinn response: %s" % out.get("status"))
        return json.dumps({"url": URL, "form": form, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        qs = d["result"]["qs"]
        tax = float(qs["Bifreidagjold"])
        return {"5200": tax}

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
