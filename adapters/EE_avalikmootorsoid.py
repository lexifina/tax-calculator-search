"""
EE_avalikmootorsoid: Estonia Maksu- ja Tolliamet (EMTA) mootorsõidukimaksu kalkulaator.
Calculates annual motor vehicle tax (mootorsõidukimaks, aastamaks) under OECD 5200.
REST API: https://avalik.emta.ee/msm-public/v3/vehicle-tax/calculate
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "EE_avalikmootorsoid"
URL = "https://avalik.emta.ee/mootorsoidukimaks"
API_URL = "https://avalik.emta.ee/msm-public/v3/vehicle-tax/calculate"

META = {
    "id": ID,
    "country": "EE",
    "name": "Maksu- ja Tolliamet mootorsõidukimaksu kalkulaator",
    "tax": "Mootorsõidukimaks (aastamaks)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "json-api",
    "case_kind": "vehicle",
    "currency": "EUR",
    "headings": {
        "5200": "Mootorsõidukimaks (aastamaks), EUR",
    },
    "families": [
        {
            "name": "petrol_passenger_co2",
            "income_key": "co2GKm",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "massKg": 1800,
                "engineKw": 100,
                "firstRegYear": 2020,
            },
            "range": [50, 300],
            "step": 10,
        },
        {
            "name": "petrol_passenger_mass",
            "income_key": "massKg",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "fuel": "petrol",
                "co2GKm": 150,
                "engineKw": 100,
                "firstRegYear": 2020,
            },
            "range": [1200, 3000],
            "step": 100,
        },
    ],
    "range": [50, 300],
    "step": 10,
    "edges": [117, 150, 200, 250],
    "law_urls": [
        "https://www.riigiteataja.ee/akt/110082024001",
        "https://www.emta.ee/eraklient/maksud-ja-tasumine/muud-maksud/mootorsoidukimaks",
    ],
    "law_keywords": ["Mootorsõidukimaksu seadus", "aastamaks", "baasosa", "CO2 eriheite osa", "massiosa"],
}

INPUTS = {
    "calculationYear": "2026 (tax_year)",
    "category": "M1 (vehicleKind car)",
    "seats": "5",
    "initialRegDate": "firstRegYear (YYYY-01-01)",
    "estInitialRegDate": "firstRegYear (YYYY-01-01)",
    "maxMass": "massKg",
    "maxNetPower": "engineKw",
    "co2Wltp": "co2GKm",
    "fuelCombination": "YHEKYTUSELINE",
    "engineType": "BENSIIN / DIISEL / ELEKTER based on fuel",
}


def snap(x):
    return int(round(x))


def run(case):
    co2 = snap(case.get("co2GKm", 150))
    mass = snap(case.get("massKg", 1800))
    power = snap(case.get("engineKw", 100))
    reg_year = snap(case.get("firstRegYear", 2020))
    if reg_year < 1900 or reg_year > 2026:
        reg_year = 2020
    reg_date = f"{reg_year}-01-01"

    fuel = case.get("fuel", "petrol").lower()
    if fuel == "diesel":
        engine_type = "DIISEL"
    elif fuel in ("electric", "elektri"):
        engine_type = "ELEKTER"
    else:
        engine_type = "BENSIIN"

    params = {
        "calculationYear": "2026",
        "category": "M1",
        "seats": "5",
        "initialRegDate": reg_date,
        "estInitialRegDate": reg_date,
        "maxMass": str(mass),
        "maxNetPower": str(power),
        "co2Wltp": str(co2),
        "fuelCombination": "YHEKYTUSELINE",
        "engineType": engine_type,
    }

    url = f"{API_URL}?{urllib.parse.urlencode(params)}"

    def get():
        status, body = fetch(url, method="GET")
        if status != 200:
            raise FetchError(f"HTTP {status} from {url}: {body[:200]}")
        return body

    def parse(body):
        try:
            data = json.loads(body.decode("utf-8") if isinstance(body, bytes) else body)
        except Exception as e:
            raise FetchError(f"Invalid JSON from {url}: {e}")

        if not data.get("ok"):
            raise FetchError(f"API error from {url}: {data}")

        yearly = data.get("data", {}).get("yearlyFee", {})
        total_tax = yearly.get("totalPrice")
        if total_tax is None:
            raise FetchError(f"No totalPrice in response: {yearly}")

        return {"5200": float(total_tax)}

    return cached(ID, params, get, parse)
