"""Switzerland (Fribourg / FR): Impôt sur le gain immobilier (2026).
Leaflet: https://www.fr.ch/document/121756 (raw/CH_fr121756/source.txt).
Statute: Loi sur les impôts cantonaux directs (LICD, RSF 631.1) art. 51 al. 1 (rates 22%/20%/18%/16%/14%/12%/10%);
Loi sur les impôts communaux (LICo, RSF 632.1) art. 18 al. 1 (60 centimes additionnels = 60% of cantonal tax).
Note: Leaflet does not state the Art. 51 al. 3 exemption (< 6,000 CHF) or the Art. 51 al. 2 40% surcharge (> 400,000 CHF
for holding < 5 years); points are placed in [10,000 .. 350,000] CHF inside the leaflet's stated scope.
Heading: 1100:Impôt sur les gains immobiliers (model gap: CH model does not compute cantonal real-estate gains tax).
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr121756'
HEAD = '1100:Impôt sur les gains immobiliers'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt sur le gain immobilier (cantonal + communal)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.fr.ch/document/121756',
    'headings': {HEAD: 'Impôt cantonal + communal sur le gain immobilier (CHF)'},
    'families': [
        {'name': 'held_le_2y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_le_4y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_le_6y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_le_8y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_le_10y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_le_15y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
        {'name': 'held_gt_15y', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'FR'}}},
    ],
    'law_urls': [
        'https://bdlf.fr.ch/app/fr/texts_of_law/631.1',   # LICD (official collection of Fribourg law)
        'https://bdlf.fr.ch/app/fr/texts_of_law/632.1',   # LICo
    ],
}

INPUTS = {
    'gain immobilier': 'extra.gain / wages (CHF)',
    'durée de propriété': 'family (held_le_2y .. held_gt_15y)',
    'canton': 'household.region (FR)',
}


def _load_rates():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    pcts = [int(m.group(1)) for m in re.finditer(r'>\s*(\d+)\s*%', text)]
    comm = re.search(r'correspond au\s+(\d+)%', text)
    if len(pcts) != 7 or not comm:
        raise ValueError(f'Unexpected source.txt format in {ID}: pcts={pcts}, comm={comm}')
    comm_mult = 1.0 + int(comm.group(1)) / 100.0
    fams = ['held_le_2y', 'held_le_4y', 'held_le_6y', 'held_le_8y', 'held_le_10y', 'held_le_15y', 'held_gt_15y']
    return dict(zip(fams, pcts)), comm_mult


def points():
    rates, comm_mult = _load_rates()
    gains = [10000, 50000, 150000, 350000]
    pts = []
    for fam, pct in rates.items():
        for g in gains:
            case = {
                'wages': 0,
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'FR'},
                'adult': {'capitalGains': g},
                'extra': {'gain': g, 'holding_band': fam},
            }
            cantonal = g * (pct / 100.0)
            total = round(cantonal * comm_mult, 2)
            pts.append(F.pt(fam, case, g, {HEAD: total}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
