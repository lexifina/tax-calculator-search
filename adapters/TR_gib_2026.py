"""Turkey: Revenue Administration (GİB) Dijital Vergi Dairesi — Gelir Vergisi Hesaplama 2026. Kind json-api.

Official JSON endpoint backing https://dijital.gib.gov.tr/hesaplamalar/GelirVergisiHesaplama:
computes annual personal income tax (GVK m. 103) on taxable income base (matrah).
Uses tur="0" (Ücret Dışı / non-wage schedule) and vergiDonemi="012026122026" for annual net self-employment income in 2026.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "TR_gib_2026"
PAGE_URL = "https://dijital.gib.gov.tr/hesaplamalar/GelirVergisiHesaplama"
API_URL = "https://dijital.gib.gov.tr/apigateway/verification/gelir-vergisi/hesapla"

META = {
    "id": ID,
    "country": "TR",
    "tax": "Personal income tax — Gelir Vergisi Hesaplama (GİB, GVK m. 103, 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": PAGE_URL,
    "kind": "json-api",
    "currency": "TRY",
    "headings": {"1100": "gelirVergisi"},
    "families": [
        {"name": "self_employed", "income_key": "selfEmployment", "case": {"age": 40}},
    ],
    "range": [50000, 7000000],
    "step": 1,
    "edges": [190000, 400000, 1000000, 5300000],
    "law_urls": ["https://www.mevzuat.gov.tr/MevzuatMetin/1.4.193.pdf"],
    "law_keywords": ["Gelir Vergisi", "103", "matrah", "Ücret Dışı", "serbest meslek"],
}

INPUTS = {
    "matrah": "selfEmployment",
    "tur": "\"0\" (Ücret Dışı / non-wage schedule, GVK m. 103)",
    "vergiDonemi": "\"012026122026\" (01/2026-12/2026)",
}


def snap(x):
    return max(0, int(round(x)))


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    items = d.get("gelirVergisi") or []
    if not items or "gelirVergisi" not in items[0]:
        raise FetchError("TR_gib_2026: missing gelirVergisi in response: %r" % (raw[:200],))
    return {"1100": float(items[0]["gelirVergisi"])}


def run(case):
    matrah = snap(case.get("selfEmployment", 0) or 0)
    tur = "0"
    donem = "012026122026"
    key = {"vergiDonemi": donem, "tur": tur, "matrah": matrah}

    def get_raw():
        payload = json.dumps({
            "data": {"data": [{"tur": tur, "vergiDonemi": donem, "matrah": str(matrah)}]},
            "toBeLink": False,
        }).encode("utf-8")
        st, body = fetch(
            API_URL,
            method="POST",
            data=payload,
            headers={"Accept": "application/json", "Content-Type": "application/json"},
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return body

    return cached(ID, key, get_raw, _parse)
