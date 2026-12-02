"""
MK_customskalkulator3: North Macedonia Customs Administration (Царинска управа)
Motor Vehicle Tax calculator (Информативен калкулатор за пресметка на данок на моторни возила).
Law: Закон за данок на моторни возила (OECD 5200).
Form endpoint: https://ite.customs.gov.mk:8070/userForm
"""
import os
import sys
import re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "MK_customskalkulator3"
URL = "https://customs.gov.mk/mk-MK/pocetna/biznis-zaednica/tarifa-vrednost-i-poteklo/kalkulator-za-dmv.nspx"
POST_URL = "https://ite.customs.gov.mk:8070/userForm"

META = {
    "id": ID,
    "country": "MK",
    "name": "Царинска Управа Калкулатор за пресметка на данок на моторни возила",
    "tax": "Данок на моторни возила (ДМВ)",
    "tax_year": "2024",
    "model_year": 2025,
    "url": URL,
    "kind": "html-form",
    "case_kind": "vehicle",
    "currency": "EUR",
    "headings": {
        "5200": "Данок на моторни возила (вкупно), EUR",
    },
    "families": [
        {
            "name": "passenger_petrol_value",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "co2GKm": 120,
                "registeredThisYear": True,
            },
            "range": [5000, 50000],
            "step": 2500,
        },
        {
            "name": "passenger_petrol_co2",
            "income_key": "co2GKm",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "value": 20000,
                "registeredThisYear": True,
            },
            "range": [50, 250],
            "step": 10,
        },
        {
            "name": "passenger_diesel_value",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "diesel",
                "co2GKm": 120,
                "registeredThisYear": True,
            },
            "range": [5000, 50000],
            "step": 2500,
        },
    ],
    "range": [5000, 50000],
    "step": 2500,
    "edges": [10000, 12000, 15000, 20000, 30000],
    "law_urls": [
        "https://customs.gov.mk/mk-MK/pocetna/za-nas/carinska-regulativa/zakon-za-danok-na-motorni-vozila.nspx",
    ],
    "law_keywords": ["Закон за данок на моторни возила", "ДМВ", "Царинска управа", "моторни возила"],
}

INPUTS = {
    "cena": "value (vehicle value in EUR)",
    "CO2": "co2GKm (CO2 emissions in g/km)",
    "statusNaVozilo": "'NOVO' if registeredThisYear else 'STARO'",
    "vidNaVozilo": "'PATNICKO' for passenger car",
    "tipNaGorivo": "'DIZEL' if fuel == 'diesel' else 'BENZIN'",
    "geoAreaID": "'AT' (EU origin)",
    "testStandard": "'WLTP'",
}


def snap(x):
    return int(round(x))


def run(case):
    value = snap(case.get("value", 20000))
    co2 = snap(case.get("co2GKm", 120))
    fuel = str(case.get("fuel", "petrol")).lower()
    tip_gorivo = "DIZEL" if fuel == "diesel" else "BENZIN"
    status_vozilo = "STARO" if case.get("used", False) else "NOVO"

    params = {
        "statusNaVozilo": status_vozilo,
        "vidNaVozilo": "PATNICKO",
        "cena": str(value),
        "geoAreaID": "AT",
        "CO2": str(co2),
        "tipNaGorivo": tip_gorivo,
        "testStandard": "WLTP",
    }

    def get():
        status, body = fetch(POST_URL, method="POST", data=params)
        if status != 200:
            raise FetchError(f"HTTP {status} from {POST_URL}: {body[:200]}")
        return body

    def parse(body):
        html = body.decode("utf-8", errors="replace") if isinstance(body, bytes) else body
        m = re.search(r"Вкупно\s*\(ЕУР\):</td>\s*<td[^>]*>([\d\.,\s]+)</td>", html)
        if not m:
            raise FetchError(f"Could not find total in response: {html[:300]}")
        total = float(m.group(1).replace(" ", "").replace(",", ""))
        return {"5200": total}

    return cached(ID, params, get, parse)
