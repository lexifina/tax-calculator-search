"""France: URSSAF mon-entreprise Simulateur de revenus pour auxiliaire médical. Kind api.

Computes annual social security contributions (CARPIMKO + Urssaf, OECD 2300),
CSG-CRDS (OECD 1100), and income tax (Impôt sur le revenu, OECD 1100) for healthcare auxiliaries (infirmier, kinésithérapeute, etc.)
in profession libérale under the 2026 rules via the official URSSAF mon-entreprise Publicodes API.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

ID = "FR_monentrepauxiliaire"
URL = "https://mon-entreprise.urssaf.fr/simulateurs/profession-liberale/auxiliaire-medical"
API_URL = "https://mon-entreprise.urssaf.fr/api/v1/evaluate"

META = {
    "id": ID,
    "country": "FR",
    "tax": "Cotisations sociales + CSG-CRDS + Impôt sur le revenu (Auxiliaire médical)",
    "name": "URSSAF mon-entreprise Simulateur auxiliaire médical",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "api",
    "currency": "EUR",
    "headings": {
        "1100:incomeTax": "Impôt sur le revenu (annuel)",
        "1100:CSG-CRDS des travailleurs indépendants": "CSG-CRDS (annuel)",
        "2300": "Cotisations sociales hors CSG-CRDS (annuel)",
    },
    "families": [
        {"name": "single", "income_key": "selfEmployment", "case": {"age": 40, "married": False, "children": [], "adult": {"frLiberalFund": "carpimko"}}},
    ],
    "range": [10000, 200000],
    "step": 1000,
    "edges": [11497, 29315, 47100, 83823, 180294],
    "law_urls": [URL],
    "law_keywords": ['auxiliaire médical', 'CARPIMKO', 'cotisations sociales', 'impôt sur le revenu'],
}

INPUTS = {
    "dirigeant . indépendant . revenu professionnel": "selfEmployment",
}


def snap(x):
    return round(float(x) / 1000.0) * 1000.0


def run(case):
    rev_pro = int(round(snap(float(case.get("selfEmployment", 0) or 0))))

    def get():
        sit = {
            "entreprise . activité . nature": "'libérale'",
            "entreprise . activité . nature . libérale . réglementée": "oui",
            "entreprise . catégorie juridique": "'EI'",
            "entreprise . catégorie juridique . EI . auto-entrepreneur": "non",
            "entreprise . imposition": "'IR'",
            "entreprise . imposition . régime": "'réel'",
            "dirigeant . indépendant . PL . métier": "'santé . auxiliaire médical'",
            "dirigeant . indépendant . revenu professionnel": f"{rev_pro} €/an",
            "impôt . méthode de calcul": "'barème standard'",
        }
        exprs = [
            "impôt . montant",
            "dirigeant . indépendant . cotisations et contributions",
            "dirigeant . indépendant . cotisations et contributions . CSG-CRDS",
        ]
        body = json.dumps({"situation": sit, "expressions": exprs}).encode("utf-8")
        st, raw = fetch(API_URL, method="POST", data=body, headers={"Content-Type": "application/json"})
        if st in (403, 429):
            raise Refused(f"HTTP {st}")
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return raw

    def parse(b):
        vals = [e.get("nodeValue") for e in json.loads(b.decode("utf-8")).get("evaluate", [])]
        if len(vals) != 3 or any(v is None for v in vals):
            raise FetchError(f"Incomplete Publicodes response: {vals}")
        ir, tot, csg = float(vals[0]), float(vals[1]), float(vals[2])
        return {
            "1100:incomeTax": round(ir, 2),
            "1100:CSG-CRDS des travailleurs indépendants": round(csg, 2),
            "2300": round(tot - csg, 2),
        }

    return cached(ID, {"v": 2, "rev_pro": rev_pro, "tax_year": "2026"}, get, parse, ext="json")
