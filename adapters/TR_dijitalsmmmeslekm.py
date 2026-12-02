"""Official calculator adapter for Turkey GİB Dijital Vergi Dairesi - Serbest Meslek Makbuzu Hesaplama.

Endpoint: https://dijital.gib.gov.tr/apigateway/verification/smm/hesapla
Computes withholding tax (stopaj - GVK m. 94) and VAT (KDV) for self-employed professionals.
"""
from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

for _p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import _base
import net

ID = "TR_dijitalsmmmeslekm"
API_URL = "https://dijital.gib.gov.tr/apigateway/verification/smm/hesapla"

META: dict[str, Any] = {
    "id": ID,
    "country": "TR",
    "tax": "Gelir Vergisi Stopajı (GVK m.94) ve KDV (Serbest Meslek Makbuzu)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://dijital.gib.gov.tr/hesaplamalar/SmmMeslekMakbuzuHesaplama",
    "kind": "json-api",
    "currency": "TRY",
    "headings": {
        "1100": "stopajTutari",
        "5111": "kdvTutari",
    },
    "families": [
        {
            "name": "single_self_employed",
            "income_key": "selfEmployment",
            "case": {"age": 40},
        },
    ],
    "range": [10000, 1000000],
    "step": 1000,
    "edges": [10000, 50000, 100000],
    "law_urls": ["https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=193&MevzuatTur=1&MevzuatTertip=4"],
    "law_keywords": ["serbest meslek", "stopaj", "GVK 94"],
}

INPUTS = {
    "hesaplanacakTutar": "selfEmployment (gross professional receipt before VAT)",
    "stopajOrani": "fixed YUZDE_YIRMI (20% withholding rate under GVK m. 94/2)",
    "kdvOrani": "fixed YUZDE_YIRMI (20% standard VAT rate)",
    "hesaplamaTipi": "fixed BRUT_UCRET_KDV_HARIC",
}


def snap(x: float | int) -> int:
    return int(round(x))


def _clean_amount(val: Any) -> float:
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).replace("₺", "").replace(" ", "").strip()
    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def run(case: dict[str, Any]) -> dict[str, Any]:
    amt = case.get("selfEmployment") or case.get("wages") or 0
    val = max(0, snap(amt))

    key = {"val": val}
    payload = {
        "hesaplamaTipi": "BRUT_UCRET_KDV_HARIC",
        "stopajOrani": "YUZDE_YIRMI",
        "kdvOrani": "YUZDE_YIRMI",
        "hesaplanacakTutar": val,
    }

    def fetch_fn() -> bytes:
        st, body = net.fetch(
            API_URL,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/plain, */*",
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            },
            data=json.dumps(payload),
        )
        if st != 200:
            raise net.FetchError(f"HTTP {st}: {body[:200]!r}")
        return body

    def parse_fn(raw_bytes: bytes) -> dict[str, float]:
        data = json.loads(raw_bytes.decode("utf-8"))
        outputs = {}
        if "stopajTutari" in data:
            outputs["1100"] = _clean_amount(data["stopajTutari"])
        if "kdvTutari" in data:
            outputs["5111"] = _clean_amount(data["kdvTutari"])
        return outputs

    return _base.cached(ID, key, fetch_fn, parse_fn, ext="json")
