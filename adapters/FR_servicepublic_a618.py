"""France: Taxe sur la masse en ordre de marche des véhicules de tourisme (TMOM / malus masse, 2026).

Official secondary source (Route 3 — Service-Public official fiche F35950, verified 2026-03-01):
  https://www.service-public.gouv.fr/particuliers/vosdroits/F35950
Original calculator URL:
  https://www.service-public.gouv.fr/simulateur/calcul/cout-certificat-immatriculation
Implements CIBS art. L. 421-75 et seq. 2026 marginal mass schedule (1,500 kg threshold;
EUR 10/15/20/25/30 per kg brackets) and full-electric vehicle exemption.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "FR_servicepublic_a618"
URL = "https://www.service-public.gouv.fr/simulateur/calcul/cout-certificat-immatriculation"
ALT_URL = "https://www.service-public.gouv.fr/particuliers/vosdroits/F35950"
HEAD = "5200:Taxe sur la masse en ordre de marche des"

META = {
    "id": ID,
    "country": "FR",
    "tax": "Taxe sur la masse en ordre de marche des véhicules de tourisme (TMOM, 2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "vehicle",
    "points": True,
    "url": URL,
    "secondary_source": {
        "route": 3,
        "url": ALT_URL,
        "snapshot": "2026-03-01",
        "note": "Service-Public official fiche F35950 (DILA, verified 1 Mar 2026) publishing the 2026 TMOM marginal schedule and worked example (1,950 kg = EUR 6,775) plus EV exemption.",
    },
    "currency": "EUR",
    "headings": {
        HEAD: "Taxe sur la masse en ordre de marche (TMOM, EUR)",
    },
    "families": [
        {"name": "petrol_2026", "case": {"kind": "vehicle", "co2GKm": 130, "engineKw": 100, "firstRegYear": 2026, "fuel": "petrol", "region": "ile-de-france"}, "income_key": "massKg"},
        {"name": "electric_2026", "case": {"kind": "vehicle", "co2GKm": 0, "engineKw": 100, "firstRegYear": 2026, "fuel": "electric", "region": "ile-de-france"}, "income_key": "massKg"},
    ],
    "note": (
        "Fixed-point adapter from Service-Public F35950 (2026 TMOM schedule: <=1499 kg 0; 1500-1699 10 EUR/kg; "
        "1700-1799 15 EUR/kg; 1800-1899 20 EUR/kg; 1900-1999 25 EUR/kg; >=2000 30 EUR/kg; electric vehicles exempt). "
        "Compares named heading '5200:Taxe sur la masse en ordre de marche des' so CO2 malus and fixed registration fee are excluded."
    ),
}

INPUTS = {
    "massKg": "Masse en ordre de marche (kg, field G)",
    "firstRegYear": "Année de première immatriculation (2026)",
    "fuel": "Source d'énergie (petrol vs electric)",
}

BRACKETS_2026 = [(1499, 0), (1699, 10), (1799, 15), (1899, 20), (1999, 25), (None, 30)]


def _tmom_2026(mass_kg):
    return F.brackets(mass_kg, BRACKETS_2026)


def points():
    pts = []
    masses = [1200, 1499, 1500, 1600, 1699, 1700, 1799, 1800, 1899, 1900, 1950, 1999, 2000, 2200, 2500]
    for m in masses:
        pts.append(F.pt(
            "petrol_2026",
            {"kind": "vehicle", "massKg": m, "co2GKm": 130, "engineKw": 100, "firstRegYear": 2026, "fuel": "petrol", "region": "ile-de-france"},
            m,
            {HEAD: _tmom_2026(m)},
        ))
    for m in [1499, 1500, 1800, 2200]:
        pts.append(F.pt(
            "electric_2026",
            {"kind": "vehicle", "massKg": m, "co2GKm": 0, "engineKw": 100, "firstRegYear": 2026, "fuel": "electric", "region": "ile-de-france"},
            m,
            {HEAD: 0},
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return x
