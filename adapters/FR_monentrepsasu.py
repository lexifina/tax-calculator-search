"""URSSAF mon-entreprise official SASU simulator via Publicodes REST API.

Simulator page: https://mon-entreprise.urssaf.fr/simulateurs/sasu
Official JSON API: https://mon-entreprise.urssaf.fr/api/v1/evaluate
Default situation mirrors the simulator defaults: SASU (SAS à associé unique),
président / dirigeant assimilé-salarié (régime général de sécurité sociale),
impôt sur le revenu (barème standard), salaire brut annuel.
API evaluates as of 01/07/2026 (tax year 2026).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _base
import net

ID = 'FR_monentrepsasu'
API_URL = 'https://mon-entreprise.urssaf.fr/api/v1/evaluate'

META = {
    'id': ID,
    'country': 'FR',
    'tax': 'URSSAF mon-entreprise: SASU dirigeant assimilé salarié contributions and income tax',
    'tax_year': 2026,
    'model_year': 2026,
    'url': 'https://mon-entreprise.urssaf.fr/simulateurs/sasu',
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'EUR',
    'headings': {
        '1100': 'impôt . montant',
        '2100': 'salarié . cotisations . salarié',
        '2200': 'salarié . cotisations . employeur',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married_2ch', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 0}, 'children': [8, 12]}},
    ],
    'range': [15000, 250000],
    'step': 100,
    'edges': [21622, 34600, 48060, 75000, 120000, 192240],
    'law_urls': ['https://mon-entreprise.urssaf.fr/simulateurs/sasu'],
    'law_keywords': ['SASU', 'assimilé salarié', 'cotisations sociales', 'CSG', 'CRDS', 'impôt sur le revenu', 'PASS'],
}

INPUTS = {
    'salarié . contrat . salaire brut': 'wages',
    'impôt . foyer fiscal . situation de famille': 'married',
    'impôt . foyer fiscal . enfants à charge': 'children',
}

EXPRESSIONS = [
    {'valeur': 'impôt . montant', 'unité': '€/an'},
    {'valeur': 'salarié . cotisations . salarié', 'unité': '€/an'},
    {'valeur': 'salarié . cotisations . employeur', 'unité': '€/an'},
    'date',
]


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))


def _payload(case):
    gross = snap(case.get('wages', case.get('selfEmployment', 0)))
    married = bool(case.get('married', False))
    n_children = len(case.get('children') or [])
    situation = {
        'entreprise . catégorie juridique': "'SAS'",
        'entreprise . associés': "'unique'",
        'salarié . contrat . salaire brut': f'{gross} €/an',
        'impôt . méthode de calcul': "'barème standard'",
        'impôt . foyer fiscal . situation de famille': "'couple'" if married else "'célibataire'",
        'impôt . foyer fiscal . enfants à charge': n_children,
    }
    return {'situation': situation, 'expressions': EXPRESSIONS}


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode('utf-8'))
    if d.get('situationError'):
        raise ValueError(f"situationError: {d['situationError']}")
    ev = d.get('evaluate') or []
    if len(ev) < 3:
        raise ValueError(f'unexpected evaluate payload: {raw_bytes[:200]!r}')
    ir = ev[0].get('nodeValue')
    ee = ev[1].get('nodeValue')
    er = ev[2].get('nodeValue')
    if ir is None or ee is None or er is None:
        raise ValueError(f'missing nodeValue: ir={ir} ee={ee} er={er}')
    return {
        '1100': round(float(ir), 2),
        '2100': round(float(ee), 2),
        '2200': round(float(er), 2),
    }


def run(case):
    payload = _payload(case)
    key = {
        'wages': snap(case.get('wages', case.get('selfEmployment', 0))),
        'married': bool(case.get('married', False)),
        'children': len(case.get('children') or []),
    }

    def fetch_fn():
        st, body = net.fetch(
            API_URL,
            method='POST',
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
        )
        if st != 200:
            raise RuntimeError(f'HTTP {st}: {body[:200]!r}')
        return body

    return _base.cached(ID, key, fetch_fn, _parse, ext='json')
