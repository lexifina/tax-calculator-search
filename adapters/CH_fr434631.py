"""Switzerland (Fribourg / FR): Barème de l'impôt sur la fortune en vigueur dès 2021 (État au 01.01.2026).

Official source: https://www.fr.ch/document/434631 (raw/CH_fr434631/source.txt).
Statute: LICD (RSF 631.1) Art. 66. Base cantonal wealth tax (coefficient 1.00) on taxable net wealth
rounded down to the nearest CHF 1,000. Above CHF 1,200,000, flat 2.90 permille on total taxable wealth.
Fixed-point adapter.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr434631'
HEAD = '4200'
URL = 'https://www.fr.ch/document/434631'
AMOUNTS = [
    25000, 50000, 50500, 75000, 100000, 150000, 200000, 300000,
    400000, 500000, 700000, 850000, 1000000, 1100000, 1200000,
    1201000, 1500000, 2000000,
]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg barème de l'impôt sur la fortune (impôt de base, État au 01.01.2026)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: "Impôt de base sur la fortune (Fribourg, LICD art. 66, 2026)"},
    'families': [
        {
            'name': 'single_fr_wealth',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'FR'}},
        },
    ],
    'edges': [50000, 100000, 200000, 400000, 700000, 1000000, 1200000, 1201000],
    'note': 'Fribourg SCC tariff sheet État au 01.01.2026 (base cantonal tax, coeff 1.00, rounded down to CHF 1,000).',
}


def _load_schedule():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    text = open(src, encoding='utf-8').read()
    m0 = re.search(r"Pour les\s+([\d']+)\s+premiers francs\s+([\d.]+)\s*‰", text)
    bands = []
    if m0:
        hi = int(m0.group(1).replace("'", ''))
        bands.append((0, hi, float(m0.group(2))))
    for m in re.finditer(r"comprise entre\s+([\d']+)[.\-]*\s*et\s+([\d']+)[.\-]*\s+([\d.]+)\s*‰", text):
        lo = int(m.group(1).replace("'", '')) - 1
        hi = int(m.group(2).replace("'", ''))
        bands.append((lo, hi, float(m.group(3))))
    m_top = re.search(r"supérieurs à\s+([\d']+)[.\-]*\s+([\d.]+)\s*‰", text)
    if len(bands) != 7 or not m_top:
        raise ValueError(f'Unexpected source.txt format in {ID}: bands={len(bands)}, top={m_top}')
    top_thr = int(m_top.group(1).replace("'", '')) - 1
    top_rate = float(m_top.group(2))
    return bands, top_thr, top_rate


def _calc_wealth_tax(wealth, bands, top_thr, top_rate):
    w = (int(wealth) // 1000) * 1000
    if w <= 0:
        return 0.0
    if w > top_thr:
        return round(w * (top_rate / 1000.0), 2)
    tax = 0.0
    for lo, hi, pm in bands:
        if w > lo:
            tax += (min(w, hi) - lo) * (pm / 1000.0)
    return round(tax, 2)


def points():
    bands, top_thr, top_rate = _load_schedule()
    pts = []
    for w in AMOUNTS:
        case = {
            'wages': 0,
            'age': 40,
            'married': False,
            'children': [],
            'household': {'region': 'FR'},
            'extra': {'net_wealth': w},
        }
        pts.append(F.pt('single_fr_wealth', case, w, {HEAD: _calc_wealth_tax(w, bands, top_thr, top_rate)}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return (int(x) // 1000) * 1000
