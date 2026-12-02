"""URSSAF mon-entreprise official artiste-auteur cotisations simulator via Publicodes REST API.

Simulator page: https://mon-entreprise.urssaf.fr/simulateurs/artiste-auteur
Official JSON API: https://mon-entreprise.urssaf.fr/api/v1/evaluate
Evaluates social security contributions (Urssaf + IRCEC) on traitements et salaires (royalties/author income).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _base
import net

API_URL = "https://mon-entreprise.urssaf.fr/api/v1/evaluate"

META = {
    "id": "FR_monentrepartisteau",
    "country": "FR",
    "tax": "social security contributions",
    "tax_year": 2026,
    "model_year": 2026,
    "url": "https://mon-entreprise.urssaf.fr/simulateurs/artiste-auteur",
    "kind": "json-api",
    "currency": "EUR",
    "headings": {
        "2300": "artiste-auteur . cotisations (Urssaf + IRCEC)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": [], "adult": {"frArtisteAuteur": True}}},
    ],
    "range": [10000, 200000],
    "step": 100,
    "edges": [21622, 48060, 96120],
}

INPUTS = {
    "Revenu en traitements et salaires": "wages",
}


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))


def run(case):
    gross = snap(case.get("wages", 0))
    key = {"id": META["id"], "gross": gross}
    payload = {
        "situation": {
            "artiste-auteur . revenus . traitements et salaires": f"{gross} €/an"
        },
        "expressions": [
            "artiste-auteur . cotisations",
            "artiste-auteur . cotisations . IRCEC",
        ],
    }

    def fetch_fn():
        st, body = net.fetch(
            API_URL,
            method="POST",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        if st != 200:
            raise RuntimeError(f"HTTP {st}: {body[:200]!r}")
        return body

    def parse_fn(raw_bytes):
        d = json.loads(raw_bytes.decode("utf-8"))
        if d.get("situationError"):
            raise ValueError(f"situationError: {d['situationError']}")
        ev = d.get("evaluate") or []
        if len(ev) < 2:
            raise ValueError(f"unexpected evaluate payload: {raw_bytes[:200]!r}")
        tot = 0.0
        for e in ev:
            val = e.get("nodeValue")
            if val is None:
                continue
            val = float(val)
            unit = e.get("unit") or {}
            denoms = unit.get("denominators") or []
            if "mois" in denoms:
                val *= 12.0
            tot += val
        return {
            "2300": round(tot, 2),
        }

    return _base.cached(META["id"], key, fetch_fn, parse_fn, ext="json")
