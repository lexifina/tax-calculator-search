"""France: Direction Générale des Finances Publiques (DGFiP) official income tax simulator (simulateur simplifié 2024 sur revenus 2023).
Kind: html-form (POST https://simulateur-ir-ifi.impots.gouv.fr/cgi-bin/calc-2024.cgi).
Headings: OECD 1100 (Impôt sur le revenu net)."""

import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'FR_simulateur2024'
META = {
    'id': ID,
    'country': 'FR',
    'tax': 'personal income tax',
    'tax_year': '2024',
    'model_year': 2024,
    'url': 'https://simulateur-ir-ifi.impots.gouv.fr/calcul_impot/2024/',
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {'1100': 'Impôt sur le revenu net (IINET / IRTOTAL)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
        {'name': 'family_2kids', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10, 8]}},
        {'name': 'pensioner', 'income_key': 'pension', 'case': {'age': 68, 'married': False, 'children': []}},
    ],
    'range': [10000, 200000],
    'step': 100,
    'edges': [11294, 28797, 82341, 177106],
    'law_urls': ['https://www.impots.gouv.fr/particulier/questions/comment-calculer-mon-impot-sur-le-revenu'],
    'law_keywords': ['barème', 'impôt sur le revenu', 'quotient familial', 'décote'],
}

INPUTS = {
    '1AJ (salaires déclarant 1)': 'wages',
    '1AS (pensions déclarant 1)': 'pension',
    '0DA (année de naissance)': '2024 - age',
    'pre_situation_famille': 'M if married else C',
    '0CF (nombre d\'enfants)': 'children',
}


def snap(x):
    return int(round(x))


def run(case):
    age = int(case.get('age', 40))
    birth_year = str(2024 - age)
    married = bool(case.get('married', False))
    raw_children = case.get('children', [])
    if isinstance(raw_children, list):
        children = len(raw_children)
    else:
        children = int(raw_children or 0)

    form = {
        '0DA': birth_year,
        'pre_situation_famille': 'M' if married else 'C',
    }
    if married:
        form['0DB'] = birth_year
    if children > 0:
        form['0CF'] = str(children)

    if 'wages' in case:
        form['1AJ'] = str(int(round(case['wages'])))
    if 'pension' in case:
        form['1AS'] = str(int(round(case['pension'])))

    query = {'form': form}

    def get():
        st, b = fetch('https://simulateur-ir-ifi.impots.gouv.fr/cgi-bin/calc-2024.cgi', method='POST', data=form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        html = b.decode('utf-8', errors='ignore')
        if 'Erreur :' in html:
            err = re.search(r'Erreur\s*:\s*([^<]+)', html)
            raise FetchError('Calculator error: %s' % (err.group(1) if err else 'unknown'))
        m = re.search(r'name=[\'\"]IRTOTAL[\'\"][^>]*value=[\'\"]\s*([0-9.]+)\s*[\'\"]', html)
        if not m:
            m = re.search(r'name=[\'\"]IINET[\'\"][^>]*value=[\'\"]\s*([0-9.]+)\s*[\'\"]', html)
        if not m:
            m = re.search(r'(?:Impôt net(?: restituable)?|Montant net de votre impôt)[^0-9]*([0-9\s]+)\s*€', html)
            if m:
                val = float(m.group(1).replace(' ', ''))
                return {'1100': val}
            raise FetchError('Could not find IRTOTAL or IINET in response')
        return {'1100': float(m.group(1))}

    return cached(ID, query, get, parse)
