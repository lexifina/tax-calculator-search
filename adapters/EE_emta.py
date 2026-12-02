"""Estonia EMTA official motor vehicle tax calculator (avalik.emta.ee/msm-public/v3/vehicle-tax/calculate).

Direct public JSON API returning annual motor vehicle tax (yearlyFee, mootorsõidukimaks, OECD 5200)
and one-time registration fee (regFee, registreerimistasu).
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

API_URL = "https://avalik.emta.ee/msm-public/v3/vehicle-tax/calculate"

META = {
    "id": "EE_emta",
    "country": "EE",
    "tax": "EMTA Motor Vehicle Tax (mootorsõidukimaks, annual vehicle tax 2026)",
    "url": "https://avalik.emta.ee/msm-public/v3/vehicle-tax/calculate?calculationYear=2026&category=M1&seats=5&initialRegDate=2021-03-01&estInitialRegDate=2026-06-01&maxMass=2100&maxNetPower=110&kerbMass=1600&co2Wltp=160&fuelCombination=YHEKYTUSELINE&engineType=BENSIIN&showRegFee=true",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "json-api",
    "currency": "EUR",
    "headings": {
        "5200": "yearlyFee.totalPrice (annual motor vehicle tax)",
    },
    "families": [
        {"name": "m1_petrol_2025", "income_key": "co2Wltp", "case": {}},
        {"name": "m1_petrol_2023", "income_key": "co2Wltp", "case": {}},
        {"name": "m1_petrol_2015", "income_key": "co2Wltp", "case": {}},
        {"name": "m1_petrol_2008", "income_key": "co2Wltp", "case": {}},
        {"name": "m1_8seat_petrol_2023", "income_key": "co2Wltp", "case": {}},
        {"name": "m1_electric_2025", "income_key": "co2Wltp", "case": {}},
        {"name": "n1_diesel_2023", "income_key": "co2Wltp", "case": {}},
    ],
    "range": (0, 300),
    "step": 1,
    "points": True,
    "notes": "EMTA public v3 motor vehicle tax API (2026). Compares annual vehicle tax yearlyFee.totalPrice (OECD 5200).",
}

INPUTS = {
    "calculationYear": "model_year",
    "category": "assets[0].vehicleKind (car->M1, van->N1)",
    "seats": "assets[0].seats",
    "initialRegDate": "assets[0].firstRegYear",
    "maxMass": "assets[0].massKg",
    "co2Wltp": "assets[0].co2GKm",
    "engineType": "assets[0].fuel (petrol->BENSIIN, diesel->DIISEL, electric->ELEKTER)",
}


def snap(x):
    return int(round(x))


def _make_case(name, cat, seats, reg_year, max_mass, co2, fuel, family, edges):
    veh = {
        "kind": "vehicle",
        "value": 25000,
        "vehicleKind": "van" if cat == "N1" else "car",
        "fuel": fuel,
        "co2GKm": co2,
        "massKg": max_mass,
        "seats": seats,
        "firstRegYear": reg_year,
        "registeredThisYear": False,
    }
    return {
        "family": family,
        "amount": co2,
        "edges": edges,
        "case": {
            "wages": 0,
            "vehicle_label": name,
            "category": cat,
            "seats": seats,
            "firstRegYear": reg_year,
            "maxMass": max_mass,
            "co2Wltp": co2,
            "fuel": fuel,
            "ext": {"assets": [veh]},
            "household": {"assets": [veh]},
        },
    }


def points():
    m1_edges = [117, 150, 200]
    n1_edges = [204]
    return [
        _make_case("m1_petrol_co2_100_2025", "M1", 5, 2025, 1800, 100, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_117_2025", "M1", 5, 2025, 1800, 117, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_118_2025", "M1", 5, 2025, 1800, 118, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_150_2025", "M1", 5, 2025, 1800, 150, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_151_2025", "M1", 5, 2025, 1800, 151, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_200_2025", "M1", 5, 2025, 2000, 200, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_co2_201_2025", "M1", 5, 2025, 2000, 201, "petrol", "m1_petrol_2025", m1_edges),
        _make_case("m1_petrol_heavy_2500kg", "M1", 5, 2023, 2500, 180, "petrol", "m1_petrol_2023", m1_edges),
        _make_case("m1_petrol_age_2015", "M1", 5, 2015, 1900, 160, "petrol", "m1_petrol_2015", m1_edges),
        _make_case("m1_petrol_age_2008", "M1", 5, 2008, 1900, 160, "petrol", "m1_petrol_2008", m1_edges),
        _make_case("m1_8seat_co2_260_2023", "M1", 8, 2023, 2600, 260, "petrol", "m1_8seat_petrol_2023", m1_edges),
        _make_case("m1_ev_2200kg_2025", "M1", 5, 2025, 2200, 0, "electric", "m1_electric_2025", []),
        _make_case("m1_ev_2600kg_2025", "M1", 5, 2025, 2600, 0, "electric", "m1_electric_2025", []),
        _make_case("n1_diesel_co2_210_2023", "N1", 3, 2023, 2800, 210, "diesel", "n1_diesel_2023", n1_edges),
    ]


_FUEL_MAP = {
    "petrol": "BENSIIN",
    "diesel": "DIISEL",
    "electric": "ELEKTER",
}


def _parse(raw_bytes):
    payload = json.loads(raw_bytes.decode("utf-8"))
    if not payload.get("ok") or not isinstance(payload.get("data"), dict):
        raise net.FetchError(f"EMTA API error: {payload}")
    yf = payload["data"].get("yearlyFee")
    if not isinstance(yf, dict) or yf.get("totalPrice") is None:
        raise net.FetchError(f"EMTA missing yearlyFee: {payload}")
    return {"5200": round(float(yf["totalPrice"]), 2)}


def run(case):
    cat = case.get("category", "M1")
    seats = int(case.get("seats", 5))
    reg_year = int(case.get("firstRegYear", 2023))
    max_mass = int(case.get("maxMass", 2000))
    co2 = int(case.get("co2Wltp", 160))
    fuel = case.get("fuel", "petrol")
    engine_type = _FUEL_MAP.get(fuel, "BENSIIN")
    reg_date = f"{reg_year}-03-01"

    params = {
        "calculationYear": "2026",
        "category": cat,
        "seats": str(seats),
        "initialRegDate": reg_date,
        "estInitialRegDate": reg_date,
        "maxMass": str(max_mass),
        "maxNetPower": "120",
        "kerbMass": str(max(1000, max_mass - 500)),
        "co2Wltp": str(co2),
        "fuelCombination": "YHEKYTUSELINE",
        "engineType": engine_type,
        "showRegFee": "true",
    }

    def fetch():
        url = API_URL + "?" + urllib.parse.urlencode(params)
        _, body = net.fetch(url, headers={"Accept": "application/json"})
        return body

    return cached(META["id"], params, fetch, _parse, ext="json")
