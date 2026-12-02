"""Ministère du Travail official salary gross-to-net simulator via URSSAF mon-entreprise.

Original page: https://travail.gouv.fr/outils-et-services-numeriques/simulateurs/simulateur-officiel-calcul-du-salaire-brut-en-net
Secondary source (Route 1, open-source): Ministère du Travail's official Code du travail numérique
(https://code.travail.gouv.fr/outils/simulateur-embauche) embeds URSSAF's mon-entreprise simulator
(https://mon-entreprise.urssaf.fr/simulateur-iframe-integration.js), open-source under MIT License:
Copyright (c) 2018-2021 beta.gouv.fr (https://github.com/betagouv/mon-entreprise).
Uses the official Publicodes evaluation API at https://mon-entreprise.urssaf.fr/api/v1/evaluate.
"""
import json
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _base
import net

API_URL = 'https://mon-entreprise.urssaf.fr/api/v1/evaluate'

META = {
    'id': 'FR_fltravailgou3',
    'country': 'FR',
    'tax': 'payroll withholding and social-security contributions (Ministère du Travail / mon-entreprise)',
    'tax_year': 2026,
    'model_year': 2026,
    'url': 'https://travail.gouv.fr/outils-et-services-numeriques/simulateurs/simulateur-officiel-calcul-du-salaire-brut-en-net',
    'kind': 'json-api',
    'currency': 'EUR',
    'secondary_source': {
        'route': 1,
        'url': 'https://github.com/betagouv/mon-entreprise',
        'snapshot': 'f214dcef8b62a2a36a2e7272fa93224300f52079',
        'note': 'MIT-licensed beta.gouv.fr/mon-entreprise Publicodes model embedded by code.travail.gouv.fr/outils/simulateur-embauche via mon-entreprise.urssaf.fr/simulateur-iframe-integration.js; evaluated via official mon-entreprise.urssaf.fr/api/v1/evaluate',
    },
    'headings': {
        '1100': 'impôt . montant',
        '2100': 'salarié . cotisations . salarié',
        '2200': "salarié . cotisations . employeur - formation professionnelle - taxe d'apprentissage (no complementary health)",
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married_2ch', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 0}, 'children': [8, 12]}},
    ],
    'range': [15000, 250000],
    'step': 100,
    'edges': [21622, 34600, 48060, 75000, 120000, 192240],
    'law_urls': [
        'https://code.travail.gouv.fr/outils/simulateur-embauche',
        'https://mon-entreprise.urssaf.fr/simulateurs/salaire-brut-net',
    ],
    'law_keywords': ['cotisations sociales', 'salarié', 'CSG', 'CRDS', 'impôt sur le revenu', 'PASS', 'SMIC'],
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
    {'valeur': 'salarié . rémunération . net . à payer avant impôt', 'unité': '€/an'},
    {'valeur': 'salarié . rémunération . net . payé après impôt', 'unité': '€/an'},
    'date',
    {'valeur': 'salarié . cotisations . formation professionnelle', 'unité': '€/an'},
    {'valeur': "salarié . cotisations . taxe d'apprentissage", 'unité': '€/an'},
]


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))


def _payload(case):
    gross = snap(case.get('wages', 0))
    married = bool(case.get('married', False))
    n_children = len(case.get('children') or [])
    situation = {
        'dirigeant': 'non',
        'salarié . contrat . salaire brut': f'{gross} €/an',
        'salarié . cotisations . prévoyances . santé . montant': '0 €/mois',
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
        '2200': round(float(er) - float(ev[6].get('nodeValue') or 0) - float(ev[7].get('nodeValue') or 0), 2),
    }


def run(case):
    payload = _payload(case)
    key = {
        'wages': snap(case.get('wages', 0)),
        'married': bool(case.get('married', False)),
        'children': len(case.get('children') or []),
        'v': 'R1h0',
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

    return _base.cached(META['id'], key, fetch_fn, _parse, ext='json')
