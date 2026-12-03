"""Switzerland (Fribourg / FR): Prestations en capital provenant de la prévoyance — Barème dès 2023 (in force 2026).

Official source: https://www.fr.ch/document/489686 (raw/CH_fr489686/source.txt).
Statute: LICD (RSF 631.1) Art. 39 (al. 1-5). Separate cantonal simple tax on lump-sum pension/provident capital
benefits: exempt if annual net total < CHF 10,000 (al. 4); CHF 10,000 deduction for married or single parent
supporting children (al. 2bis); 1%/2%/3%/4%/5% on CHF 50,000 brackets (al. 2); 50% tax reduction on disability
loss-of-earnings capital benefits (al. 5).
Fixed-point adapter.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr489686'
HEAD = '1100:Impôt sur les prestations en capital'
URL = 'https://www.fr.ch/document/489686'
AMOUNTS = [5000, 9500, 10000, 25000, 50000, 75000, 100000, 120000, 150000, 200000, 250000, 500000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt sur les prestations en capital de prévoyance (impôt cantonal simple, LICD art. 39)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt cantonal simple sur les prestations en capital (Fribourg, LICD art. 39, 2026)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 65, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'FR'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 65, 'married': True, 'spouse': {'wages': 0}, 'children': [], 'wages': 0, 'household': {'region': 'FR'}}},
        {'name': 'single_disability', 'income_key': 'wages', 'case': {'age': 50, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'FR'}}},
    ],
    'edges': [9500, 10000, 50000, 100000, 150000, 200000, 250000],
    'note': 'Fribourg SCC tariff sheet (applicable dès 2023, in force 2026): cantonal simple tax before cantonal/municipal multipliers.',
}


def _load_params():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    text = open(src, encoding='utf-8').read().replace('\u2019', "'")
    rates = [int(m.group(1)) for m in re.finditer(r"–\s*(\d+)\s*%\s+pour", text)]
    m_step = re.search(r"premiers\s+([\d']+)\s+francs", text)
    m_ded = re.search(r"déduction de\s+([\d']+)\s+francs", text)
    m_ex = re.search(r"inférieur à\s+([\d']+)\s+francs\s+sont exonérées", text)
    m_dis = re.search(r"déduction de\s+(\d+)\s*%\s+est accordée", text)
    if len(rates) != 5 or not (m_step and m_ded and m_ex and m_dis):
        raise ValueError(f'Unexpected source.txt format in {ID}: rates={rates}')
    return {
        'rates': rates,
        'step': int(m_step.group(1).replace("'", '')),
        'married_ded': int(m_ded.group(1).replace("'", '')),
        'exempt_lt': int(m_ex.group(1).replace("'", '')),
        'disability_red_pct': int(m_dis.group(1)),
    }


def _calc(amount, married, disability, p):
    if amount < p['exempt_lt']:
        return 0.0
    taxable = max(0.0, amount - (p['married_ded'] if married else 0))
    tax = 0.0
    rem = taxable
    for i, r in enumerate(p['rates']):
        if rem <= 0:
            break
        chunk = rem if i == len(p['rates']) - 1 else min(rem, p['step'])
        tax += chunk * (r / 100.0)
        rem -= chunk
    if disability:
        tax *= (1.0 - p['disability_red_pct'] / 100.0)
    return round(tax, 2)


def points():
    p = _load_params()
    pts = []
    specs = [
        ('single', False, False, 65),
        ('married', True, False, 65),
        ('single_disability', False, True, 50),
    ]
    for fam, married, dis, age in specs:
        for amt in AMOUNTS:
            case = {
                'wages': 0,
                'age': age,
                'married': married,
                'children': [],
                'household': {'region': 'FR'},
                'extra': {'pensionCapitalBenefit': amt, 'isDisabilityCapital': dis},
            }
            if married:
                case['spouse'] = {'wages': 0}
            pts.append(F.pt(fam, case, amt, {HEAD: _calc(amt, married, dis, p)}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
