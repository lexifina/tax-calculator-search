"""URSSAF mon-entreprise official cessation d'activite (EI) simulator via Publicodes REST API.

Simulator page: https://mon-entreprise.urssaf.fr/simulateurs/cessation-activité
Official JSON API: https://mon-entreprise.urssaf.fr/api/v1/evaluate
Default situation mirrors EI (not auto-entrepreneur), IR regime reel, 0 EUR expenses,
with entreprise . en cessation d'activite = oui and date de cessation = 30/06/2026 (181 days)
or 01/03/2026 (60 days, < 90 days minimum base exemption) depending on family.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _base
import net

ID = 'FR_monentrepcessation'
API_URL = 'https://mon-entreprise.urssaf.fr/api/v1/evaluate'

META = {
    'id': ID,
    'country': 'FR',
    'tax': "URSSAF mon-entreprise: cessation d'activite (EI) social security contributions",
    'tax_year': 2026,
    'model_year': 2026,
    'url': 'https://mon-entreprise.urssaf.fr/simulateurs/cessation-activité',
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'EUR',
    'headings': {
        '2300': 'dirigeant . indépendant . cotisations et contributions - formation professionnelle (CFP)',
    },
    'families': [
        {
            'name': 'cessation_midyear_30jun',
            'income_key': 'selfEmployment',
            'case': {
                'age': 40,
                'married': False,
                'children': [],
                'cessationDate': '30/06/2026',
                'adult': {
                    'simplifiedRegime': False,
                    'businessActivity': 'profession',
                    'frProfessionSelfEmploymentDistinct': True,
                    'frProfessionL6311': True,
                    'frIndependentStandardHealth': True,
                    'frAffiliationDays': 181,
                },
            },
        },
        {
            'name': 'cessation_lt90d_01mar',
            'income_key': 'selfEmployment',
            'case': {
                'age': 40,
                'married': False,
                'children': [],
                'cessationDate': '01/03/2026',
                'adult': {
                    'simplifiedRegime': False,
                    'businessActivity': 'profession',
                    'frProfessionSelfEmploymentDistinct': True,
                    'frProfessionL6311': True,
                    'frIndependentStandardHealth': True,
                    'frAffiliationDays': 60,
                },
            },
        },
    ],
    'range': [5000, 150000],
    'step': 100,
    'edges': [10000, 23832, 48060, 50000, 100000],
    'law_urls': [
        'https://mon-entreprise.urssaf.fr/simulateurs/cessation-activité',
        'https://www.urssaf.fr/accueil/independant/comprendre-vos-cotisations/calcul-cotisations.html',
    ],
    'law_keywords': ['cessation', 'proratisation', 'PASS', 'cotisations sociales', 'travailleur non salarié', 'CSG', 'CRDS'],
}

INPUTS = {
    "entreprise . chiffre d'affaires": 'selfEmployment',
    "entreprise . en cessation d'activité": 'cessation',
    'entreprise . date de cessation': 'cessationDate',
}

EXPRESSIONS = [
    'dirigeant . indépendant . cotisations et contributions',
    'dirigeant . indépendant . cotisations et contributions . formation professionnelle',
    'date',
]


def snap(x):
    return max(0, int(round(float(x) / 100.0) * 100))


def _payload(case):
    rev = snap(case.get('selfEmployment', case.get('wages', 0)))
    dt = case.get('cessationDate', '30/06/2026')
    situation = {
        'entreprise . catégorie juridique': "'EI'",
        'entreprise . catégorie juridique . EI . auto-entrepreneur': 'non',
        'entreprise . imposition': "'IR'",
        'entreprise . imposition . régime': "'réel'",
        "entreprise . chiffre d'affaires": f'{rev} €/an',
        'entreprise . charges': '0 €/an',
        "entreprise . en cessation d'activité": 'oui',
        'entreprise . date de cessation': f"'{dt}'",
    }
    return {'situation': situation, 'expressions': EXPRESSIONS}


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode('utf-8'))
    ev = d.get('evaluate') or []
    if len(ev) < 2:
        raise ValueError(f'unexpected evaluate payload: {raw_bytes[:200]!r}')
    ssc = ev[0].get('nodeValue')
    cfp = ev[1].get('nodeValue')
    if ssc is None or cfp is None:
        raise ValueError(f'missing nodeValue: ssc={ssc} cfp={cfp}')
    return {
        '2300': round(float(ssc) - float(cfp), 2),
    }


def run(case):
    payload = _payload(case)
    key = {
        'rev': snap(case.get('selfEmployment', case.get('wages', 0))),
        'dt': case.get('cessationDate', '30/06/2026'),
        'v': 'R1cess',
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
