"""Bangladesh VAT and Turnover Tax — VAT and Supplementary Duty Act 2012.

Derived from held official statute
texts (bdlaws.minlaw.gov.bd/act-print-1106.html, SHA256 6710a61bc6f2...):
- s. 15(3): standard VAT rate 15% on taxable domestic supply net value (minus s. 46 input VAT credit).
- s. 2(48): turnover tax enlistment threshold BDT 3,000,000 (effective 9 Jan 2025+).
- s. 2(57): VAT registration threshold BDT 5,000,000 (effective 9 Jan 2025+).
- s. 63(1),(4): 4% turnover tax on statutory turnover for enlisted businesses (no input credit).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BD_nbrvat'
META = {
    'id': ID,
    'country': 'BD',
    'tax': 'NBR VAT calculator',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'BDT',
    'kind': 'table',
    'case_kind': 'supply',
    'ready': True,
    'points': True,
    'families': [
        {'name': 'registered_vat_15pct'},
        {'name': 'turnover_tax_4pct'},
        {'name': 'below_enlistment'},
    ],
    'headings': {
        '5111:Value added tax': 'Value added tax (15% standard, s. 15(3))',
        '5112:Turnover tax': 'Turnover tax (4%, s. 63)',
    },
    'url': 'https://nbr.gov.bd/nbr_transferposting/e-services/vatcalculator/eng',
    'secondary_source': {
        'route': 3,
        'url': 'http://bdlaws.minlaw.gov.bd/act-print-1106.html',
        'snapshot': '2026-11-26 held bd_vat_current.html (SHA256 6710a61bc6f2bdd0f72cd9e809fa7be0a3d35c258233be75230a1e805f257993)',
        'note': (
            'VAT and Supplementary Duty Act 2012 ss. 2(48) (BDT 30 lakh enlistment), '
            '2(57) (BDT 50 lakh registration), 15(3) (15% VAT), 46 (input credit), 63 (4% turnover tax).'
        ),
    },
    'notes': 'Domestic ordinary supplies (`good=other`) across registered 15% VAT (with/without inputs), 4% turnover tax, and below-threshold regimes.',
}


def _vat_15(amount: int) -> int:
    return (amount * 1500) // 10000


def points():
    pts = []
    # 1. Registered VAT 15% (output - input)
    for net, inp in [
        (0, 0),
        (100_000, 0),
        (500_000, 0),
        (1_000_000, 0),
        (5_000_000, 0),
        (10_000_000, 0),
        (1_000_000, 400_000),
        (2_500_000, 1_000_000),
        (6_000_000, 2_000_000),
    ]:
        due = _vat_15(net) - _vat_15(inp)
        pts.append(F.pt(
            'registered_vat_15pct',
            {
                'kind': 'supply',
                'net': net,
                'inputs_net': inp,
                'good': 'other',
                'flags': {'vatRegime': 'registered'},
                'ext': {'date': '2026-07-01'},
            },
            net - inp,
            {'5111:Value added tax': due},
            edges=[5_000_000],
            note=f'BD VAT 15% registered: net={net}, inputs={inp}',
        ))

    # 2. Enlisted turnover tax 4% (prior 12m in (3M, 5M], next 12m <= 5M)
    for base in [500_000, 1_500_000, 3_500_000, 4_500_000]:
        tt = (base * 400) // 10000
        pts.append(F.pt(
            'turnover_tax_4pct',
            {
                'kind': 'supply',
                'net': base,
                'good': 'other',
                'flags': {
                    'vatRegime': 'turnover',
                    'vatPrevious12MonthsTurnover': 4_000_000,
                    'vatNext12MonthsTurnover': 4_000_000,
                    'vatTurnoverTaxBase': base,
                },
                'ext': {'date': '2026-07-01'},
            },
            base,
            {'5111:Value added tax': 0, '5112:Turnover tax': tt},
            edges=[3_000_000, 5_000_000],
            note=f'BD 4% turnover tax on base={base}',
        ))

    # 3. Below enlistment threshold (<= 3,000,000)
    for net in [500_000, 2_000_000, 3_000_000]:
        pts.append(F.pt(
            'below_enlistment',
            {
                'kind': 'supply',
                'net': net,
                'good': 'other',
                'flags': {
                    'vatRegime': 'belowThreshold',
                    'vatPrevious12MonthsTurnover': net,
                    'vatNext12MonthsTurnover': net,
                },
                'ext': {'date': '2026-07-01'},
            },
            net,
            {'5111:Value added tax': 0},
            edges=[3_000_000],
            note=f'BD below enlistment threshold: turnover={net}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='bd_vat_act2012_excerpt.txt')
