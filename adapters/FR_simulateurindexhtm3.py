"""France: Impôt sur la fortune immobilière (IFI, 2026) — Route 3 official formula.

Replaces the impots.gouv.fr IFI simulator
`https://simulateur-ir-ifi.impots.gouv.fr/ifi/2026/calcul_ifi/index.htm`
with the official Service-Public / DILA guide F138 ("Calcul de l'impôt sur la fortune
immobilière (IFI)", verified 2026-03-06) implementing CGI art. 977-980.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FR_simulateurindexhtm3'

META = {
    'id': ID,
    'country': 'FR',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Impôt sur la fortune immobilière (IFI)',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'threshold_and_decote'},
        {'name': 'brackets'},
        {'name': 'debt_deduction'},
    ],
    'headings': {
        '4200:Impôt sur la fortune immobilière': 'Impôt sur la fortune immobilière (IFI)',
    },
    'source_url': 'https://simulateur-ir-ifi.impots.gouv.fr/ifi/2026/calcul_ifi/index.htm',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.service-public.gouv.fr/particuliers/vosdroits/F138',
        'snapshot': '2026-03-06',
        'note': (
            'Official Service-Public / DILA page F138 (verified 6 March 2026, CGI art. 977-980): '
            'entry threshold > 1,300,000 EUR, progressive brackets from 800,000 EUR (0.50% to 1.50%), '
            'decote 17,500 - 1.25% * net taxable real estate wealth for 1,300,000 < P <= 1,400,000 EUR, '
            'and deductible real-estate debts. Original impots.gouv.fr simulator returns HTTP 403 on POST.'
        ),
    },
}

_BRACKETS = (
    (800_000, 0.0),
    (1_300_000, 0.005),
    (2_570_000, 0.007),
    (5_000_000, 0.010),
    (10_000_000, 0.0125),
    (float('inf'), 0.015),
)


def _ifi(net_wealth):
    if net_wealth <= 1_300_000:
        return 0
    tax = 0.0
    prev = 0
    for cap, rate in _BRACKETS:
        if net_wealth <= prev:
            break
        slice_amt = min(net_wealth, cap) - prev
        tax += slice_amt * rate
        prev = cap
    if net_wealth <= 1_400_000:
        decote = max(0.0, 17_500.0 - 0.0125 * net_wealth)
        tax = max(0.0, tax - decote)
    return int(round(tax))


def _case(value, debt=0, wages=2_000_000):
    asset = {'kind': 'realEstate', 'value': value}
    if debt:
        asset['debt'] = debt
    return {
        'wages': wages,
        'age': 45,
        'ext': {'assets': [asset]},
    }


def points():
    pts = []
    # 1. Threshold and decote band (1,300,000 - 1,400,000 EUR)
    for val in (800_000, 1_000_000, 1_300_000, 1_300_001, 1_325_000, 1_350_000, 1_375_000, 1_400_000):
        pts.append(F.pt(
            'threshold_and_decote',
            _case(val),
            val,
            {'4200:Impôt sur la fortune immobilière': _ifi(val)},
            edges=(1_300_000, 1_400_000),
            note=f'IFI net realEstate={val}',
        ))

    # 2. Progressive brackets up to >10M EUR
    for val in (1_500_000, 2_000_000, 2_570_000, 3_000_000, 5_000_000, 6_000_000, 10_000_000, 12_000_000, 15_000_000):
        pts.append(F.pt(
            'brackets',
            _case(val),
            val,
            {'4200:Impôt sur la fortune immobilière': _ifi(val)},
            edges=(2_570_000, 5_000_000, 10_000_000),
            note=f'IFI net realEstate={val}',
        ))

    # 3. Deductible real-estate debt
    for val, debt in ((1_800_000, 500_000), (1_800_000, 450_000), (2_500_000, 500_000), (4_000_000, 1_000_000)):
        net = val - debt
        pts.append(F.pt(
            'debt_deduction',
            _case(val, debt=debt),
            net,
            {'4200:Impôt sur la fortune immobilière': _ifi(net)},
            note=f'gross={val}, debt={debt}, net={net}',
        ))

    return F.number(pts)


run = F.runner(ID, points, raw_name='F138.html')
