"""France: ANIL real-estate acquisition duty calculator (frais de notaire / DMTO, 2026).
URL: https://www.anil.org/outils/outils-de-calcul/frais-dacquisition-dits-frais-de-notaire/
JSON endpoint discovered from the page script: POST https://www.anil.org/_api/fraisnotaire.
Computes droits d'enregistrement (DMTO, OECD 4400) for residential purchases across departments,
property type (existing vs new build), and first-time buyer status (primo-accédant)."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "FR_anil"
URL = "https://www.anil.org/outils/outils-de-calcul/frais-dacquisition-dits-frais-de-notaire/"
API_URL = "https://www.anil.org/_api/fraisnotaire"

META = {
    "id": ID,
    "country": "FR",
    "tax": "Departmental real-estate transfer duty (DMTO / droits d'enregistrement)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "json-api",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "4400": "droits_enregistrement (DMTO, EUR)",
    },
    "families": [
        {"name": "paris_existing", "case": {"age": 45}, "income_key": "price"},
        {"name": "paris_first_time", "case": {"age": 45}, "income_key": "price"},
        {"name": "indre_existing", "case": {"age": 45}, "income_key": "price"},
        {"name": "paris_new", "case": {"age": 45}, "income_key": "price"},
    ],
    "range": [50000, 2000000],
    "step": 50000,
    "points": True,
    "note": (
        "ANIL frais de notaire API (POST /_api/fraisnotaire). Extracts droits_enregistrement (DMTO, OECD 4400); "
        "excludes notary emoluments, disbursements, and 0.1% land registry security fee (CSI). "
        "Note ANIL primo_accedants=\"1\" means owner of main residence in last 2 years (NOT first-time buyer); "
        "\"2\" means first-time buyer (primo-accédant)."
    ),
}

INPUTS = {
    "type_operation": "operation (\"2\"=existing dwelling, \"1\"=new build, \"3\"=land)",
    "primo_accedants": "first_home (False->\"1\" recent owner, True->\"2\" first-time buyer)",
    "localisation_du_bien": "location (\"0\"=metropolitan France/Corsica, or DOM code)",
    "departement_du_bien": "department (2-digit department code, e.g. \"75\", \"36\")",
    "montant_notaire": "price (purchase price, EUR)",
    "montant_mobilier": "0 (no furniture deduction)",
    "modalite_financement": "\"sans_emprunt\" (cash purchase)",
    "montant_pret_principal": "0",
    "montant_prets_aides": "0",
}


def snap(x):
    return max(10000, int(round(x / 1000.0)) * 1000)


def _make_point(family, price, department, operation="2", first_home=False):
    pur = {
        "kind": "home",
        "price": int(price),
        "region": str(department),
        "firstHome": bool(first_home),
        "additionalHome": False,
    }
    if str(operation) == "1":
        pur["newBuild"] = True
    return {
        "family": family,
        "amount": int(price),
        "edges": [100000, 300000, 800000],
        "case": {
            "wages": 0,
            "age": 45,
            "price": int(price),
            "department": str(department),
            "operation": str(operation),
            "first_home": bool(first_home),
            "household": {"purchases": [pur]},
            "ext": {"purchases": [pur]},
        },
    }


def points():
    pts = []
    for price in (100000, 300000, 800000):
        pts.append(_make_point("paris_existing", price, "75", operation="2", first_home=False))
    for price in (100000, 300000, 800000):
        pts.append(_make_point("paris_first_time", price, "75", operation="2", first_home=True))
    for price in (100000, 300000, 800000):
        pts.append(_make_point("indre_existing", price, "36", operation="2", first_home=False))
    for price in (100000, 300000, 800000):
        pts.append(_make_point("paris_new", price, "75", operation="1", first_home=False))
    return pts


def _query(payload):
    st, body = net.fetch(
        API_URL,
        method="POST",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Origin": "https://www.anil.org",
            "Referer": URL,
        },
    )
    if st != 200:
        raise FetchError(f"HTTP {st} from {API_URL}: {body[:200]!r}")
    return body


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode("utf-8"))
    if "droits_enregistrement" not in d:
        raise FetchError(f"Missing droits_enregistrement in ANIL response: {raw_bytes[:200]!r}")
    return {"4400": round(float(d["droits_enregistrement"]), 2)}


def run(case):
    price = int(round(case.get("price", 300000)))
    dept = str(case.get("department", "75"))
    op = str(case.get("operation", "2"))
    first_home = bool(case.get("first_home", False))
    loc = str(case.get("location", "0"))
    payload = {
        "type_operation": op,
        "primo_accedants": "2" if first_home else "1",
        "localisation_du_bien": loc,
        "departement_du_bien": dept,
        "montant_notaire": price,
        "montant_mobilier": 0,
        "modalite_financement": "sans_emprunt",
        "montant_pret_principal": 0,
        "montant_prets_aides": 0,
    }
    return cached(ID, payload, lambda: _query(payload), _parse, ext="json")
