"""Taiwan: Taipei City Department of Finance (臺北市稅捐稽徵處) Vehicle License Tax Calculator (使用牌照稅稅額試算).
URL: https://services.arpa.tpctax.dof.gov.taipei/platetaxcal/indexpay.html
Kind: js-app, case_kind: vehicle (OECD 5200).
Computes annual Vehicle License Tax for private passenger cars (自用小客車) based on cylinder displacement (engineCcm)
under Article 6 of the Vehicle License Tax Act (使用牌照稅法).
"""
import atexit
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "TW_dof"
URL = "https://services.arpa.tpctax.dof.gov.taipei/platetaxcal/indexpay.html"

META = {
    "id": ID,
    "country": "TW",
    "tax": "Taiwan Vehicle License Tax (Taipei City Department of Finance / 臺北市稅捐稽徵處 牌照稅試算)",
    "tax_year": "undated",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "case_kind": "vehicle",
    "currency": "TWD",
    "headings": {"5200": "使用牌照稅稅額, TWD"},
    "families": [
        {
            "name": "private_passenger_car",
            "income_key": "engineCcm",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "seats": 5,
                "household": {},
            },
        },
    ],
    "range": [400, 8000],
    "step": 100,
    "edges": [
        500, 501, 600, 601, 1200, 1201, 1800, 1801, 2400, 2401,
        3000, 3001, 4200, 4201, 5400, 5401, 6600, 6601, 7800, 7801,
    ],
    "law_urls": ["https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340095"],
    "law_keywords": ["使用牌照稅法", "自用小客車", "汽缸總排氣量", "稅額表"],
}

INPUTS = {
    "ecar": "no (非電動車)",
    "car_type": "1 (自用小客車)",
    "car_size": "engineCcm mapped to displacement bracket option (1 to 11)",
    "date": "yes (全年度)",
}

_WORKER_CODE = r"""
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://services.arpa.tpctax.dof.gov.taipei/platetaxcal/indexpay.html"

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

def init_page():
    page.goto(URL, timeout=30000)
    page.click('#ecar2')
    page.select_option('#car_type', '1')

init_page()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    opt = str(req.get('option', '4'))
    
    try:
        page.select_option('#car_size', opt)
        txt = page.inner_text('#showbox')
        m = re.search(r'使用牌照稅稅額：(\d+)元', txt)
        if not m:
            print(json.dumps({'error': f'Failed to parse tax from text: {txt}'}), flush=True)
        else:
            tax = int(m.group(1))
            print(json.dumps({'tax': tax, 'raw': txt.strip()}), flush=True)
    except Exception as e:
        print(json.dumps({'error': str(e)}), flush=True)
"""

_proc = None


def _worker():
    global _proc
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = (
            f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
            + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
        )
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


def _ccm_to_option(ccm):
    if ccm <= 500:
        return "1"
    elif ccm <= 600:
        return "2"
    elif ccm <= 1200:
        return "3"
    elif ccm <= 1800:
        return "4"
    elif ccm <= 2400:
        return "5"
    elif ccm <= 3000:
        return "6"
    elif ccm <= 4200:
        return "7"
    elif ccm <= 5400:
        return "8"
    elif ccm <= 6600:
        return "9"
    elif ccm <= 7800:
        return "10"
    else:
        return "11"


def run(case):
    ccm = snap(case.get("engineCcm", 1600))
    opt = _ccm_to_option(ccm)
    req = {"engineCcm": ccm, "option": opt}

    def get():
        p = _worker()
        p.stdin.write(json.dumps(req) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise FetchError("Playwright worker exited unexpectedly")
        res = json.loads(line)
        if "error" in res:
            raise FetchError(f"Worker error: {res['error']}")
        return json.dumps({"url": URL, "req": req, "res": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        tax = float(d["res"]["tax"])
        return {"5200": tax}

    return cached(ID, req, get, parse)
