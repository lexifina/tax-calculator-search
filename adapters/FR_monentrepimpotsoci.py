"""URSSAF mon-entreprise official corporate income tax (IS) simulator via Publicodes REST API.

Simulator page: https://mon-entreprise.urssaf.fr/simulateurs/impot-societe
Official JSON API: https://mon-entreprise.urssaf.fr/api/v1/evaluate
Evaluates corporate income tax (impôt sur les sociétés) for tax year 2026.
Case kind: company.
"""
import json
import os
import sys

for _p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import _base
import net

ID = 'FR_monentrepimpotsoci'
API_URL = 'https://mon-entreprise.urssaf.fr/api/v1/evaluate'

META = {
    'id': ID,
    'country': 'FR',
    'tax': 'impôt sur les sociétés',
    'tax_year': 2026,
    'model_year': 2026,
    'url': 'https://mon-entreprise.urssaf.fr/simulateurs/impot-societe',
    'kind': 'json-api',
    'case_kind': 'company',
    'currency': 'EUR',
    'headings': {
        '1200': 'entreprise . imposition . IS . montant',
    },
    'families': [
        {
            'name': 'pme_reduced',
            'income_key': 'profit',
            'case': {'kind': 'company', 'turnover': 500000},
            'range': [1000, 200000],
        },
        {
            'name': 'large_standard',
            'income_key': 'profit',
            'case': {'kind': 'company', 'turnover': 20000000},
            'range': [5000, 500000],
        },
    ],
    'range': [1000, 300000],
    'step': 100,
    'edges': [42500],
    'law_urls': ['https://mon-entreprise.urssaf.fr/simulateurs/impot-societe'],
    'law_keywords': ['impôt sur les sociétés', 'IS', 'taux réduit', 'résultat fiscal'],
}

INPUTS = {
    'entreprise . imposition . IS . résultat imposable': 'profit',
    'entreprise . chiffre d\'affaires': 'turnover',
}


def snap(x):
    return max(0, int(round(float(x))))


def _payload(case):
    profit = snap(case.get('profit', 0))
    turnover = snap(case.get('turnover', profit * case.get('turnover_mult', 1)))
    situation = {
        'entreprise . imposition': "'IS'",
        'entreprise . imposition . IS . résultat imposable': f'{profit} €/an',
        'entreprise . chiffre d\'affaires': f'{turnover} €/an',
    }
    return {
        'situation': situation,
        'expressions': ['entreprise . imposition . IS . montant'],
    }


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode('utf-8'))
    if d.get('situationError'):
        raise ValueError(f"situationError: {d['situationError']}")
    ev = d.get('evaluate') or []
    if not ev:
        raise ValueError(f'unexpected evaluate payload: {raw_bytes[:200]!r}')
    amt = ev[0].get('nodeValue')
    if amt is None:
        raise ValueError(f'missing nodeValue: {ev[0]!r}')
    return {
        '1200': round(float(amt), 2),
    }


def run(case):
    profit = snap(case.get('profit', 0))
    turnover = snap(case.get('turnover', profit * case.get('turnover_mult', 1)))
    key = {'profit': profit, 'turnover': turnover}
    payload = _payload(case)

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
