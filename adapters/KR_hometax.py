"""South Korea: National Tax Service (Hometax) Simplified Wage Withholding Tax
Calculator (근로소득 간이세액표, effective 2026-03-01). Kind json-api."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import FetchError

ID = "KR_hometax"
URL = "https://teht.hometax.go.kr/websquare/websquare.html?w2xPath=/ui/sf/a/a/UTESFAAF99.xml"
API = "https://teht.hometax.go.kr/wqAction.do?actionId=ATESFAAA025R01&screenId=UTESFAAF99&popupYn=false&realScreenId="
APPLC_DATE = "20260301"

META = {
    "id": ID,
    "country": "KR",
    "tax": "Wage Income Tax & Local Income Tax (NTS Hometax Simplified Table)",
    "tax_year": "2026",
    "url": URL,
    "kind": "json-api",
    "model_year": 2026,
    "currency": "KRW",
    "headings": {
        "1100": "12 * (lbrIncSmpTxamtDVO.inctx + lbrIncSmpTxamtDVO.lclInctx)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
        {
            "name": "married_2child",
            "income_key": "wages",
            "case": {"age": 35, "married": True, "children": [10, 12]},
        },
    ],
    "range": [12000000, 300000000],
    "step": 12000,
    "edges": [12720000, 120000000, 168000000],
    "points": True,
}

INPUTS = {
    "mmSnw": "wages (annual / 12, KRW)",
    "ddcTrgtFmlyCnt": "1 + married + len(children) (clamped 1..11)",
    "chldCnt": "count of children aged 8..20 (0..ddcTrgtFmlyCnt-1)",
}


def snap(x):
    return int(round(x / 12000.0)) * 12000


def _fetch(monthly, fmly_cnt, chld_cnt):
    if monthly < 1060000:
        return json.dumps({
            "resultMsg": {"result": "S"},
            "lbrIncSmpTxamtDVO": {
                "inctx": 0,
                "lclInctx": 0,
                "pmtTxamtSum": 0,
                "note": "below_1060000_monthly_threshold",
            },
            "mmSnw": monthly,
            "ddcTrgtFmlyCnt": fmly_cnt,
            "chldCnt": chld_cnt,
            "applcYrMmDd": APPLC_DATE,
        }).encode("utf-8")
    payload = {
        "smpTxamtIncClCd": "01",
        "applcYrMmDd": APPLC_DATE,
        "mmSnw": str(monthly),
        "ddcTrgtFmlyCnt": str(fmly_cnt),
        "chldCnt": str(chld_cnt),
    }
    st, body = net.fetch(
        API,
        method="POST",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=UTF-8",
            "Accept": "application/json",
            "Referer": URL,
        },
    )
    if st != 200:
        raise FetchError(f"HTTP {st}")
    return body


def _parse(body):
    data = json.loads(body.decode("utf-8", errors="replace"))
    rm = data.get("resultMsg") or {}
    if rm.get("result") != "S":
        raise FetchError(f"Hometax error: {rm.get('code')} {rm.get('msg')}")
    dvo = data.get("lbrIncSmpTxamtDVO") or {}
    inctx = float(dvo.get("inctx") or 0)
    lcl = float(dvo.get("lclInctx") or 0)
    total = float(dvo.get("pmtTxamtSum") or (inctx + lcl))
    return {"1100": round(total * 12.0, 2)}


def run(case):
    wages = snap(case.get("wages", 0))
    monthly = int(round(wages / 12.0))
    married = 1 if case.get("married") else 0
    raw_ch = case.get("children", [])
    if isinstance(raw_ch, (list, tuple)):
        n_ch = len(raw_ch)
        n_ch_8_20 = sum(
            1 for a in raw_ch
            if (isinstance(a, dict) and 8 <= int(a.get("age", 10)) <= 20)
            or (not isinstance(a, dict) and 8 <= int(a) <= 20)
        )
    else:
        n_ch = int(raw_ch or 0)
        n_ch_8_20 = n_ch
    fmly_cnt = max(1, min(11, 1 + married + n_ch))
    chld_cnt = max(0, min(n_ch_8_20, fmly_cnt - 1))
    key = {
        "mmSnw": monthly,
        "ddcTrgtFmlyCnt": fmly_cnt,
        "chldCnt": chld_cnt,
        "applcYrMmDd": APPLC_DATE,
    }
    return cached(ID, key, lambda: _fetch(monthly, fmly_cnt, chld_cnt), _parse)

_POINTS_WAGES = {
    "single": [
        12000000, 12588000, 12708000, 12720000, 12732000, 12852000,
        15372000, 19692000, 21660000, 21864000, 21876000, 21888000,
        22092000, 25224000, 32052000, 32304000, 32364000, 32376000,
        32388000, 32700000, 41388000, 42456000, 42876000, 42888000,
        42900000, 43320000, 44544000, 44988000, 45000000, 45012000,
        45456000, 53016000, 67908000, 69300000, 69984000, 69996000,
        70008000, 70692000, 86988000, 99264000, 100260000, 100272000,
        100284000, 101280000, 111420000, 112740000, 113868000, 113880000,
        113892000, 115020000, 118800000, 119988000, 120000000, 120012000,
        121200000, 142728000, 166320000, 182832000, 234204000, 300000000,
    ],
    "married_2child": [
        12000000, 12588000, 12708000, 12720000, 12732000, 12852000,
        14220000, 14244000, 14376000, 14388000, 14400000, 14532000,
        16836000, 19944000, 23628000, 27996000, 33156000, 39288000,
        46536000, 55128000, 65304000, 69312000, 69996000, 70008000,
        70020000, 70704000, 77364000, 91644000, 98772000, 99756000,
        99768000, 99780000, 100764000, 108564000, 118800000, 119400000,
        119988000, 120000000, 120012000, 120588000, 120600000, 120612000,
        121200000, 121800000, 128604000, 152340000, 166320000, 167988000,
        168000000, 168012000, 169680000, 180468000, 183276000, 185112000,
        185124000, 185136000, 186972000, 213780000, 253248000, 300000000,
    ],
}


def points():
    out = []
    for fam in META["families"]:
        base = fam["case"]
        married = 1 if base.get("married") else 0
        raw_ch = base.get("children", [])
        n_ch = len(raw_ch) if isinstance(raw_ch, (list, tuple)) else int(raw_ch or 0)
        fmly_cnt = max(1, min(11, 1 + married + n_ch))
        for w in _POINTS_WAGES[fam["name"]]:
            c = dict(
                base,
                wages=w,
                household={
                    "withholdingPeriod": "year",
                    "krMonthlyPay": int(round(w / 12.0)),
                    "withholdingFamily": fmly_cnt,
                },
            )
            out.append({"family": fam["name"], "case": c, "amount": w, "edges": []})
    return out
