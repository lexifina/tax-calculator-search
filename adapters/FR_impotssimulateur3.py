"""France: Simulateur des taxes d'urbanisme (Taxe d'aménagement + Taxe d'archéologie préventive, 2026).
URL: https://www.impots.gouv.fr/simulateur-des-taxes-durbanisme
Live JSON API discovered from the official Drupal calculator script:
GET https://www.impots.gouv.fr/simulateur-tu/calcul-tu
Computes Taxe d'aménagement (communal, departmental, regional in IDF) and Taxe d'archéologie préventive
(0.4%) for 2026 building permits in Paris (dep 75, IDF, valeur forfaitaire 1011 EUR/m2, taux 5%/2.5%/1%)
and Lyon (dep 69, hors IDF, valeur forfaitaire 892 EUR/m2, taux 4.5%/2.5%).
"""
import json, os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "FR_impotssimulateur3"
URL = "https://www.impots.gouv.fr/simulateur-des-taxes-durbanisme"
API_URL = "https://www.impots.gouv.fr/simulateur-tu/calcul-tu"

META = {
    "id": ID,
    "points": True,
    "families": [
        {"name": "paris_habitation_principale"},
        {"name": "paris_habitation_secondaire"},
        {"name": "lyon_habitation_principale"},
        {"name": "lyon_habitation_secondaire"},
    ],
    "country": "FR",
    "tax": "Taxe d'aménagement et taxe d'archéologie préventive (taxes d'urbanisme)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "json-api",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "4400": "montantTotal (Taxe d'aménagement + Taxe d'archéologie préventive, EUR)",
    },
}

CITIES = {
    "paris": {
        "CdCommune": "056", "CdDepartement": "75", "CdReg": "11", "CdCommuneT": "75056",
        "delta_filtered": {"zone_application": "Communale", "departement": "75", "commune": "", "libelle_commune": "VILLE DE PARIS", "taux": 5.0},
        "delta_reg_dep": [
            {"zone_application": "Départementale", "departement": "75", "taux": 2.5},
            {"zone_application": "Régionale", "departement": "75", "taux": 1.0},
        ],
    },
    "lyon": {
        "CdCommune": "123", "CdDepartement": "69", "CdReg": "84", "CdCommuneT": "69123",
        "delta_filtered": {"zone_application": "Communale", "departement": "69", "commune": "123", "libelle_commune": "LYON", "taux": 4.5},
        "delta_reg_dep": [
            {"zone_application": "Départementale", "departement": "69", "taux": 2.5},
        ],
    },
}


def _jq_param(obj, prefix=""):
    pairs = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}[{k}]" if prefix else k
            pairs.extend(_jq_param(v, p))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            p = f"{prefix}[{i}]"
            pairs.extend(_jq_param(v, p))
    else:
        pairs.append((prefix, "" if obj is None else str(obj)))
    return pairs


def _build_payload(extra):
    city = CITIES[extra["city"]]
    surf = int(extra["surface_m2"])
    kind = extra["kind"]  # "ppal" or "sec"
    date = extra.get("date", "2026-06-01")
    payload = {
        "DtDecisionSelected": date,
        "DtDecision": date,
        "TypeAu": "PC",
        "CdCommune": city["CdCommune"],
        "CdDepartement": city["CdDepartement"],
        "CdReg": city["CdReg"],
        "CdCommuneT": city["CdCommuneT"],
        "CdPrefix": "000",
        "CdSection": "",
        "NoPlan": "",
        "delta_filtered": city["delta_filtered"],
        "delta_reg_dep": city["delta_reg_dep"],
        "onExoRAP": "0",
        "OnExoZac": "0", "OnExoPup": "0", "OnExoIntNat": "0", "OnPlanRisq": "0",
        "OnConstrVert": "0", "OnImmClasse": "0", "OnServicePublic": "0", "OnRecstrIdent": "0",
        "destination_usage": "usage_habitation",
        "OnHabPpal": "1" if kind == "ppal" else "0",
        "SurfLogHabPpalinf100": str(surf) if (kind == "ppal" and surf <= 100) else "0",
        "SurfLogHabPpale": str(surf) if (kind == "ppal" and surf > 100) else "0",
        "NbLogHabPpale": "1" if kind == "ppal" else "0",
        "SurfLocComHabPpale": "0",
        "SurfStatCCVPpal": "0",
        "SurfStatHabPpal": "0",
        "NbLogHabPpaleApTrav": "1" if kind == "ppal" else "0",
        "SurfLogHabPpaleApTrav": str(surf) if kind == "ppal" else "0",
        "OnHabSec": "1" if kind == "sec" else "0",
        "NbLogHabSec": "1" if kind == "sec" else "0",
        "SurfLogHabSec": str(surf) if kind == "sec" else "0",
        "SurfLocComHabSec": "0",
        "SurfstatCCVSec": "0",
        "SurfStatHabSec": "0",
        "OnHabSoc": "0", "SurfLogSoc": "0", "SurfLocComSoc": "0", "SurfStatCCVSoc": "0",
        "parking": "0", "NbStatCouv": "0", "pool": "0", "SurfTotPiscineInt": "0", "SurfPiscineHorsBassin": "0",
        "pool3": "0", "NbEolien": "0", "pool4": "0", "SurfPanneauSol": "0",
    }
    return payload


def run(case):
    extra = case.get("extra", {})
    key = f"{extra['city']}_{extra['kind']}_{extra['surface_m2']}_{extra.get('date', '2026-06-01')}"

    def fetch():
        qs = urllib.parse.urlencode(_jq_param(_build_payload(extra)))
        st, body = net.fetch(
            f"{API_URL}?{qs}",
            headers={"X-Requested-With": "XMLHttpRequest", "Referer": URL},
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return body

    def parse(raw):
        d = json.loads(raw.decode("utf-8"))
        srv = d.get("ServiceReponseValeur")
        if not srv or "montantTotal" not in srv:
            raise FetchError(f"Unexpected response: {raw[:200]}")
        tot = float(srv["montantTotal"])
        return {"4400": tot, "total": tot}

    return cached(ID, key, fetch, parse)


def points():
    pts = []
    specs = [
        ("paris_hab_ppal", "paris", "ppal", [60, 100, 150]),
        ("paris_hab_sec", "paris", "sec", [50, 100, 200]),
        ("lyon_hab_ppal", "lyon", "ppal", [80, 100, 180]),
        ("lyon_hab_sec", "lyon", "sec", [50, 120, 250]),
    ]
    for fam, city, kind, surfs in specs:
        for s in surfs:
            pts.append({
                "family": fam,
                "label": f"{city}_{kind}_{s}m2",
                "amount": s * 1000,
                "edges": [],
                "case": {
                    "wages": s * 1000,
                    "household": {},
                    "extra": {"city": city, "kind": kind, "surface_m2": s, "date": "2026-06-01"},
                },
            })
    return pts
