"""Nepal: Inland Revenue Department (IRD) TDS and Advance Tax Rates, FY 2083/084 (2026-27).
URL: https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%AD%E0%A5%81%E0%A4%95%E0%A5%8D%E0%A4%A4%E0%A4%BE%E0%A4%A8%E0%A5%80%E0%A4%AE%E0%A4%BE%20%E0%A4%95%E0%A4%B0%20%E0%A4%95%E0%A4%9F%E0%A5%8D%E0%A4%9F%E0%A5%80%20%E0%A4%A6%E0%A4%B0_i9a5gpm.pdf
Fixed-point adapter (worker b66, 30 Nov 2026). Source saved once: raw/NP_tds_rates_2083/source.txt.
Published rates for resident natural persons in FY 2083/084 (Income Tax Act 2058 ss. 88, 95A):
  - Dividend (s. 88(2)(ka)): 5%
  - Bank/FI/co-op deposit interest (s. 88(3)): 6%
  - Rent paid by resident person (s. 88(1)(5)): 10%
  - Listed shares gain, held > 365 days (s. 95A(2)(ka)): 7.5%
  - Listed shares gain, held <= 365 days (s. 95A(2)(ka)): 10%
  - Unlisted shares gain, resident natural person (s. 95A(2)(kha)): 10%
  - Land / private building gain, held >= 5 years (s. 95A(5)(ka)): 7.5%
  - Land / private building gain, held < 5 years (s. 95A(5)(kha)): 10%
Note: disposal/household date '2026-08-01' is inside FY 2083/084 (post-Asar 30 / 2026-07-14).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NP_tds_rates_2083'
URL = 'https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%AD%E0%A5%81%E0%A4%95%E0%A5%8D%E0%A4%A4%E0%A4%BE%E0%A4%A8%E0%A5%80%E0%A4%AE%E0%A4%BE%20%E0%A4%95%E0%A4%B0%20%E0%A4%95%E0%A4%9F%E0%A5%8D%E0%A4%9F%E0%A5%80%20%E0%A4%A6%E0%A4%B0_i9a5gpm.pdf'

META = {
    'id': ID,
    'country': 'NP',
    'tax': 'TDS and Advance Tax Rates (FY 2083/84)',
    'tax_year': '2083-84 (2026-27)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'NPR',
    'url': URL,
    'headings': {'1100': 'TDS and advance capital gains tax (Income Tax Act ss. 88, 95A)'},
    'families': [
        {'name': 'dividend', 'income_key': 'amount', 'case': {'age': 35, 'married': False}},
        {'name': 'interest', 'income_key': 'amount', 'case': {'age': 35, 'married': False}},
        {'name': 'rent', 'income_key': 'amount', 'case': {'age': 35, 'married': False}},
        {'name': 'listed_shares_long', 'income_key': 'gain', 'case': {'age': 35, 'married': False}},
        {'name': 'listed_shares_short', 'income_key': 'gain', 'case': {'age': 35, 'married': False}},
        {'name': 'unlisted_shares', 'income_key': 'gain', 'case': {'age': 35, 'married': False}},
        {'name': 'real_estate_long', 'income_key': 'gain', 'case': {'age': 35, 'married': False}},
        {'name': 'real_estate_short', 'income_key': 'gain', 'case': {'age': 35, 'married': False}},
    ],
    'extra_inputs': {
        'residential_house_rent_natural_person': 's. 88(1)(5)(kha) residential house rent paid by natural person (exempt from TDS)',
        'compulsory_acquisition_land': 's. 95A(5)(ka1) involuntary land acquisition by Nepal Govt decision (2.5%)',
    },
    'law_urls': [URL],
    'law_keywords': ['2083/084', '88', '95A', 'dividend', 'interest', 'capital gains'],
    'note': 'Official IRD Nepal TDS & Advance Tax table for FY 2083/084 (2026-27).',
}

INPUTS = {
    'capital income amount (NPR)': 'ext.incomes[{kind, amount}]',
    'capital gain (NPR)': 'ext.disposals[{kind, proceeds, cost, heldDays/heldMonths, date}]',
}

AMOUNTS = [100_000, 500_000, 1_000_000, 2_500_000, 5_000_000]
FY_DATE = '2026-08-01'


def points():
    out = []
    base = {'age': 35, 'married': False, 'children': [], 'household': {'date': FY_DATE}}
    for kind, rate in [('dividend', 0.05), ('interest', 0.06), ('rent', 0.10)]:
        for a in AMOUNTS:
            c = dict(base, ext={'incomes': [{'kind': kind, 'amount': a}]})
            out.append(F.pt(kind, c, a, {'1100': a * rate}))
    for fam, d_tmpl, rate in [
        ('listed_shares_long', {'kind': 'listedShares', 'heldDays': 400, 'date': FY_DATE}, 0.075),
        ('listed_shares_short', {'kind': 'listedShares', 'heldDays': 100, 'date': FY_DATE}, 0.10),
        ('unlisted_shares', {'kind': 'unlistedShares', 'heldDays': 400, 'date': FY_DATE}, 0.10),
        ('real_estate_long', {'kind': 'realEstate', 'heldMonths': 72, 'date': FY_DATE, 'npNonBusinessTaxable': True}, 0.075),
        ('real_estate_short', {'kind': 'realEstate', 'heldMonths': 12, 'date': FY_DATE, 'npNonBusinessTaxable': True}, 0.10),
    ]:
        for g in AMOUNTS:
            disp = dict(d_tmpl, proceeds=2 * g, cost=g)
            c = dict(base, ext={'disposals': [disp]})
            out.append(F.pt(fam, c, g, {'1100': g * rate}))
    return F.number(out)


def extra_points():
    out = []
    for a in [100_000, 1_000_000]:
        out.append(F.pt('house_rent_exempt', {'age': 35, 'household': {'date': FY_DATE}, 'ext': {'incomes': [{'kind': 'rent', 'amount': a}]}, 'extra': {'residential_house_rent_natural_person': True}}, a, {'1100': 0.0}))
    for g in [500_000, 2_000_000]:
        out.append(F.pt('land_compulsory_acq', {'age': 35, 'household': {'date': FY_DATE}, 'ext': {'disposals': [{'kind': 'realEstate', 'proceeds': 2 * g, 'cost': g, 'date': FY_DATE}]}, 'extra': {'compulsory_acquisition_land': True}}, g, {'1100': g * 0.025}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
