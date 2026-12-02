"""Luxembourg: Administration des contributions directes (ACD) online personal income tax calculator
(POST https://saturn.etat.lu/cobar/bareme/CalculPP, embedded in impotsdirects.public.lu). Kind html-form.
Computes Impôt suivant barème + Fonds pour l'emploi = Total dû for 2025 (classes 1, 1a, 2; wages and pensions)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'LU_acd'
META = {
    'id': ID,
    'country': 'LU',
    'tax': "Personal income tax and solidarity surcharge (ACD Barèmes d'impôt, salaire annuel / pension annuelle)",
    'tax_year': '2025',
    'model_year': 2025,
    'url': 'https://saturn.etat.lu/cobar/calcul-pp.jsp',
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {'1100': "Total dû (Impôt suivant barème + Fonds pour l'emploi)"},
    'families': [
        {'name': 'employee_single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'employee_married', 'income_key': 'wages', 'case': {'age': 40, 'married': True}},
        {'name': 'employee_single_parent', 'income_key': 'wages', 'case': {'age': 40, 'children': [5]}},
        {'name': 'pensioner_single', 'income_key': 'pension', 'case': {'age': 70}},
    ],
    'range': [10000, 300000],
    'step': 1,
    'edges': [13230, 50000, 150000, 234870],
    'law_urls': ['https://impotsdirects.public.lu/fr/baremes/personnes-physiques.html'],
    'law_keywords': ['barème', 'impôt sur le revenu', 'fonds pour l emploi', 'classe d impôt'],
}
INPUTS = {
    'cobar_annimp': '2025 (fixed)',
    'cobar_typrev': '21 (salaire annuel) for wages | 31 (pension annuelle) for pension',
    'cobar_clsimp': '2 if married, 1a if single with children>=1 or age>=65, else 1',
    'cobar_nbrenf': '0 (unused since 2008)',
    "cobar_montnt (Montant soumis à l'impôt, annual EUR)": 'wages | pension (annual, integer)',
}


def snap(x):
    return int(round(x))


def _parse_eu(s):
    return float(s.strip().replace('.', '').replace(',', '.'))


def run(case):
    is_pension = bool(case.get('pension')) and not case.get('wages')
    amt = int(round(case['pension'] if is_pension else case['wages']))
    typrev = '31' if is_pension else '21'
    if case.get('married'):
        clsimp = '2'
    elif bool(case.get('children')) or (case.get('age') or 40) >= 65:
        clsimp = '1a'
    else:
        clsimp = '1'
    form = {
        'cobar_annimp': META['tax_year'],
        'cobar_typrev': typrev,
        'cobar_clsimp': clsimp,
        'cobar_nbrenf': '0',
        'cobar_montnt': str(amt),
    }

    def get():
        st, b = fetch('https://saturn.etat.lu/cobar/bareme/CalculPP', 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        txt = b.decode('utf-8', 'replace')
        m = re.search(r'<th[^>]*>\s*Total\s+d[uû]\s*</th>\s*<td>([^<]+)</td>', txt, re.I)
        if not m:
            raise FetchError('Total dû not found in response')
        return {'1100': _parse_eu(m.group(1))}

    return cached(ID, form, get, parse, ext='html')
