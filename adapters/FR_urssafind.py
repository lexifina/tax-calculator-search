"""URSSAF mon-entreprise official independant (TNS) simulator via Publicodes REST API.

Simulator page: https://mon-entreprise.urssaf.fr/simulateurs/ind%C3%A9pendant
Official JSON API: https://mon-entreprise.urssaf.fr/api/v1/evaluate
Default situation mirrors the simulator defaults: entreprise individuelle (EI, not auto-entrepreneur),
impot sur le revenu (regime reel), activite liberale non reglementee, 0 EUR expenses, bareme standard.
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

API_URL = 'https://mon-entreprise.urssaf.fr/api/v1/evaluate'

META = {
    'id': 'FR_urssafind',
    'country': 'FR',
    'tax': 'URSSAF mon-entreprise: independant (TNS) contributions',
    'tax_year': 2026,
    'model_year': 2026,
    'url': 'https://mon-entreprise.urssaf.fr/simulateurs/ind%C3%A9pendant',
    'kind': 'json-api',
    'currency': 'EUR',
    # R1 30 Nov: only the contributions are compared. 1100: the calculator taxes the profit after its deductible contributions
    # (CGI art. 93, 154 bis); the model taxes selfEmployment as given (NOTES model_gap). 2300 excludes the CFP
    # (contribution a la formation professionnelle, OECD 3000-type levy, no model head).
    'headings': {
        '2300': 'dirigeant . indépendant . cotisations et contributions - formation professionnelle (CFP)',
    },
    'families': [
        {'name': 'single', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False, 'children': [], 'adult': {'simplifiedRegime': False, 'businessActivity': 'profession', 'frProfessionSelfEmploymentDistinct': True, 'frProfessionL6311': True, 'frIndependentStandardHealth': True}}},
        {'name': 'married_2ch', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'adult': {'simplifiedRegime': False, 'businessActivity': 'profession', 'frProfessionSelfEmploymentDistinct': True, 'frProfessionL6311': True, 'frIndependentStandardHealth': True}}},
    ],
    'range': [5000, 250000],
    'step': 100,
    'edges': [11497, 29315, 47100, 83823, 180294],
    'law_urls': ['https://mon-entreprise.urssaf.fr/simulateurs/ind%C3%A9pendant'],
    'law_keywords': ['cotisations sociales', 'travailleur non salarié', 'impôt sur le revenu', 'CSG', 'CRDS', 'PASS'],
}

INPUTS = {
    "entreprise . chiffre d'affaires": 'selfEmployment',
    'impôt . foyer fiscal . situation de famille': 'married',
    'impôt . foyer fiscal . enfants à charge': 'children',
}

EXPRESSIONS = [
    'impôt . montant',
    'dirigeant . indépendant . cotisations et contributions',
    'dirigeant . rémunération . net',
    'impôt . foyer fiscal . nombre de parts',
    'date',
    'dirigeant . indépendant . cotisations et contributions . formation professionnelle',
]


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))


def _payload(case):
    rev = snap(case.get('selfEmployment', case.get('wages', 0)))
    married = bool(case.get('married', False))
    n_children = len(case.get('children') or [])
    situation = {
        'entreprise . catégorie juridique': "'EI'",
        'entreprise . catégorie juridique . EI . auto-entrepreneur': 'non',
        'entreprise . imposition': "'IR'",
        'entreprise . imposition . régime': "'réel'",
        'entreprise . activité . nature': "'libérale'",
        'entreprise . activité . nature . libérale . réglementée': 'non',
        "entreprise . chiffre d'affaires": f'{rev} €/an',
        'entreprise . charges': '0 €/an',
        'impôt . méthode de calcul': "'barème standard'",
        'impôt . foyer fiscal . situation de famille': "'couple'" if married else "'célibataire'",
        'impôt . foyer fiscal . enfants à charge': n_children,
    }
    return {'situation': situation, 'expressions': EXPRESSIONS}


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode('utf-8'))
    ev = d.get('evaluate') or []
    if len(ev) < 2:
        raise ValueError(f'unexpected evaluate payload: {raw_bytes[:200]!r}')
    ir = ev[0].get('nodeValue')
    ssc = ev[1].get('nodeValue')
    if ir is None or ssc is None:
        raise ValueError(f'missing nodeValue: ir={ir} ssc={ssc}')
    cfp = ev[len(EXPRESSIONS) - 1].get('nodeValue') if len(ev) == len(EXPRESSIONS) else None
    if cfp is None:
        raise ValueError('missing CFP nodeValue')
    return {
        '2300': round(float(ssc) - float(cfp), 2),
    }


def run(case):
    payload = _payload(case)
    key = {
        'rev': snap(case.get('selfEmployment', case.get('wages', 0))),
        'married': bool(case.get('married', False)),
        'children': len(case.get('children') or []),
        'v': 'R1cfp',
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
