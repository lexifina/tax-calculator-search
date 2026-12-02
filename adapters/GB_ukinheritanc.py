"""United Kingdom: GOV.UK / HMRC Inheritance Tax standard & reduced-rate (36 % charity) rules (Route 3 official tables).
Sources (fetched, saved in raw/GB_ukinheritanc/source.txt):
  - https://www.gov.uk/government/publications/rates-and-allowances-inheritance-tax-thresholds-and-interest-rates/inheritance-tax-thresholds-and-interest-rates (updated 6 Nov 2026): Nil rate band £325,000 (6 April 2009 to 5 April 2031).
  - https://www.gov.uk/inheritance-tax: Standard rate 40 % above £325,000 threshold (0 % when left to spouse/civil partner); reduced rate 36 % if at least 10 % of net value left to charity.
  - https://www.gov.uk/hmrc-internal-manuals/inheritance-tax-manual/ihtm45010 and ihtm45011 (IHTA84/Sch1A baseline & 36 % reduced rate worked examples).
Original calculator https://www.tax.service.gov.uk/guidance/work-out-if-Inheritance-Tax-qualifies-for-reduced-rate is not machine-readable.
Fixed-point adapter: points() covers standard 40 % / spouse 0 % cases; extra_points() holds the IHTM45010 / IHTM45011 36 % charity-legacy cases."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_ukinheritanc'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Inheritance Tax (standard 40 % and Sch. 1A 36 % charity reduced rate)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/inheritance-tax-reduced-rate-calculator',
    'headings': {'4300': 'Inheritance tax'},
    'families': [
        {'name': 'child', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'child'}},
        {'name': 'other', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'other'}},
        {'name': 'spouse', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'inheritance', 'relation': 'spouse'}},
    ],
    'extra_inputs': {'charity_legacy': 'IHTA84/Sch1A charitable legacy amount qualifying for 36 % reduced rate (>= 10 % of baseline)'},
    'secondary_source': {
        'route': 3,
        'url': 'https://www.gov.uk/hmrc-internal-manuals/inheritance-tax-manual/ihtm45010',
        'snapshot': '2026-11-06',
        'note': 'HMRC Inheritance Tax Manual IHTM45010/IHTM45011 and GOV.UK IHT thresholds/rates (nil-rate band £325,000 to 5 Apr 2031; 40 % standard; 36 % reduced rate under IHTA84/Sch1A; 0 % spouse).',
    },
}
INPUTS = {'gross estate value': 'amount', 'relationship to deceased': 'relation'}

NRB = 325_000
AMOUNTS = [200_000, 325_000, 325_001, 400_000, 500_000, 750_000, 1_000_000, 2_000_000]


def _std_tax(amount, relation):
    if relation == 'spouse':
        return 0.0
    return max(0, amount - NRB) * 0.40


def points():
    out = []
    for rel in ('child', 'other', 'spouse'):
        for amt in AMOUNTS:
            case = {'kind': 'transfer', 'transfer': 'inheritance', 'amount': amt, 'relation': rel}
            out.append(F.pt(rel, case, amt, {'4300': _std_tax(amt, rel)}, [NRB]))
    return F.number(out)


def extra_points():
    # IHTM45010 example: £750,000 net estate, £50,000 charity legacy -> baseline £425,000, 10 % = £42,500 -> qualifies for 36 % on £375,000 = £135,000.
    # IHTM45011 example: £750,000 net estate, £30,000 charity legacy -> baseline £425,000, 10 % = £42,500 -> does not qualify, 40 % on £395,000 = £158,000.
    # Exact 10 % boundary on £750,000 estate: £42,500 charity legacy -> qualifies, 36 % on £382,500 = £137,700.
    cases = [
        ('charity_qualifies_ihtm45010', 750_000, 50_000, 135_000.0, 'IHTM45010: £750k estate, £50k charity >= 10 % of £425k baseline -> 36 %'),
        ('charity_boundary_10pct', 750_000, 42_500, 137_700.0, 'IHTA84/Sch1A: £750k estate, £42.5k charity = 10 % of £425k baseline -> 36 %'),
        ('charity_nonqual_ihtm45011', 750_000, 30_000, 158_000.0, 'IHTM45011: £750k estate, £30k charity < 10 % of £425k baseline -> 40 %'),
    ]
    out = []
    for fam, amt, char, tax, note in cases:
        case = {'kind': 'transfer', 'transfer': 'inheritance', 'amount': amt, 'relation': 'child', 'extra': {'charity_legacy': char}}
        out.append(F.pt(fam, case, amt, {'4300': tax}, [NRB], note=note))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
