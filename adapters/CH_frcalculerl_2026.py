"""Switzerland (Canton Fribourg): Impôt à la source online calculator (Calculer l'impôt à la source).
Backend JSON API: https://tax.fr.ch/formonline/api/bareme/cote
Heading 1100: Withholding tax on earned income (impôt à la source cantonal, communal, paroissial et fédéral direct).
Tarifs A (single), B (married, sole earner), C (married, dual earner), H (single parent).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'CH_frcalculerl_2026'
PAGE_URL = 'https://www.fr.ch/impots/impot-a-la-source/baremes-et-calculs-de-limpot-a-la-source/calculer-limpot-a-la-source'
API_URL = 'https://tax.fr.ch/formonline/api/bareme/cote'

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source (calculateur officiel de l'impôt à la source)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'json-api',
    'currency': 'CHF',
    'url': PAGE_URL,
    'headings': {'1100': 'Impôt à la source retenu'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'married_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10], 'household': {'region': 'FR'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10, 8], 'household': {'region': 'FR'}}},
        {'name': 'single_parent_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [10], 'household': {'region': 'FR'}}},
    ],
    'range': [600, 240000],
    'step': 600,
    'edges': [13200, 19800, 31800],
    'law_urls': [
        'https://bdlf.fr.ch/app/fr/texts_of_law/631.1',
        'https://www.fedlex.admin.ch/eli/cc/1991/1184_1184_1184/fr',
    ],
    'law_keywords': ["Loi sur les impôts directs cantonaux", "LICD", "Impôt à la source", "LIFD"],
}

INPUTS = {
    'revenu': 'wages',
    'etatCivil': 'married',
    'nbEnfants': 'children',
    'typeBareme': 'A, B, C, or H from civil status and children',
}


def snap(x):
    return int(round(x / 600.0) * 600) if x >= 600 else 600


def run(case):
    amt = snap(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children', []))
    spouse_wages = case.get('spouse_wages', 0)

    if married:
        bareme = 'C' if spouse_wages > 0 else 'B'
        etat = 'MARIE'
    else:
        bareme = 'H' if children > 0 else 'A'
        etat = 'CELIBATAIRE'

    key = {
        'year': META['tax_year'],
        'revenu': amt,
        'bareme': bareme,
        'nbEnfants': children,
        'etat': etat,
    }

    payload = {
        'nbJours': 360,
        'nbEnfants': children,
        'revenu': amt,
        'revenuConjoint': None,
        'tauxActivite': 1,
        'tauxAutresActivites': 0,
        'extrapolerSurTauxActivite': True,
        'travailDiscontinu': False,
        'nbHeuresTravail': None,
        'nbJoursTravail': None,
        'retenue': None,
        'commission': None,
        'contexteFiscal': {'annee': int(META['tax_year'])},
        'revenuDeterminant': None,
        'dossierTauxCommission': None,
        'etatCivil': etat,
        'typeBareme': bareme,
        'nbPersonnes': 0,
        'impotParoisse': True,
    }

    def get():
        st, b = fetch(API_URL, method='POST', data=payload, headers={'Content-Type': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:200] if b else ''))
        return b

    def parse(b):
        d = json.loads(b)
        retenue = float(d.get('retenue', 0.0) or 0.0)
        return {'1100': retenue}

    return cached(ID, key, get, parse)
