"""Sweden -- Skatteverket preliminary A-tax monthly withholding table (allmaenna skattetabeller, EntryScape JSON API)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from adapters._base import cached
from net import fetch, FetchError

ID = 'SE_skatteverket'
DATASET_URL = 'https://skatteverket.entryscape.net/rowstore/dataset/88320397-5c32-4c16-ae79-d36d95b17b95'
TABELLNR = '31'  # Stockholm 2026: kommun 30.55% + begravningsavgift 0.07% = 30.62% -> Tabell 31 (30.51%-31.50%)

META = {
    'id': ID,
    'country': 'SE',
    'tax': 'preliminary A-tax monthly withholding table (allmänna skattetabeller — månadslön, tabell 31)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': DATASET_URL,
    'kind': 'json-api',
    'currency': 'SEK',
    'headings': {'1100': 'skatteavdrag_manad_x12'},
    'families': [
        {'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'pension', 'income_key': 'pension', 'case': {'age': 70}},
    ],
    'range': [12000, 1500000],
    'step': 12,
    'edges': [],
    'law_urls': ['https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/skatteforfarandelag-20111244_sfs-2011-1244/'],
    'law_keywords': ['skattetabell', 'preliminär A-skatt', 'skatteavdrag', 'jobbskatteavdrag', 'grundavdrag'],
}

INPUTS = {
    'inkomst (månadslön, kr)': 'wages / 12 (employee, senior_employee) | pension / 12 (pension)',
    'kolumn': 'kolumn 1 (wages, age < 67) | kolumn 3 (wages, age >= 67) | kolumn 2 (pension, age >= 67) | kolumn 6 (pension, age < 67)',
    'tabellnr': '31 (Stockholm 30.55% kommun + 0.07% begravningsavgift = 30.62%, fixed)',
    'år': '2026',
}


def snap(x):
    return int(round(x / 12.0)) * 12


def _bracket_lo(m):
    if m <= 2000:
        return 1
    if m <= 20000:
        return ((m - 1) // 100) * 100 + 1
    if m <= 80000:
        return ((m - 1) // 200) * 200 + 1
    return None


def run(case):
    is_pension = bool(case.get('pension'))
    amt = case['pension'] if is_pension else case.get('wages', 0)
    age = int(case.get('age', 40))
    if is_pension:
        col = 'kolumn 2' if age >= 67 else 'kolumn 6'
    else:
        col = 'kolumn 3' if age >= 67 else 'kolumn 1'

    m = int(round(amt / 12.0))
    if m <= 0:
        lo = 1
    else:
        lo = _bracket_lo(m)

    if lo is not None:
        key = {'year': META['tax_year'], 'tabellnr': TABELLNR, 'lo': lo}
        qurl = ('%s?_limit=5&%%C3%%A5r=%s&tabellnr=%s&inkomst%%20fr.o.m.=%d'
                % (DATASET_URL, META['tax_year'], TABELLNR, lo))
    else:
        key = {'year': META['tax_year'], 'tabellnr': TABELLNR, 'pct_from': 80001}
        qurl = ('%s?_offset=481&_limit=100&%%C3%%A5r=%s&tabellnr=%s'
                % (DATASET_URL, META['tax_year'], TABELLNR))

    def get():
        st, b = fetch(qurl)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        if m <= 0:
            return {'1100': 0.0}
        d = json.loads(b.decode('utf-8'))
        for r in d.get('results', []):
            r_lo = int(r['inkomst fr.o.m.'])
            r_hi = int(r['inkomst t.o.m.']) if r.get('inkomst t.o.m.') else 10**12
            if r_lo <= m <= r_hi:
                val = int(r[col])
                if r.get('antal dgr') == '30%':
                    monthly_tax = (m * val) // 100
                else:
                    monthly_tax = val
                return {'1100': float(monthly_tax * 12)}
        raise ValueError('No table row matched monthly income %d in tabell %s' % (m, TABELLNR))

    return cached(ID, key, get, parse)
