"""Nepal: Inland Revenue Department (IRD) Corporate Income Tax Rates for Entities, FY 2083/084 (2026-27).
URL: https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%A8%E0%A4%BF%E0%A4%95%E0%A4%BE%E0%A4%AF%E0%A4%95%E0%A5%8B%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%86%E0%A4%AF%E0%A4%95%E0%A4%B0%E0%A4%95%E0%A5%8B%20%E0%A4%A6%E0%A4%B0_samwtnj.pdf
Fixed-point adapter (worker b67, 30 Nov 2026). Source saved once: raw/NP_cit_rates_2083/source.txt.
Published (Income Tax Act 2058, Schedule 1 s. 2, for FY 2083/084):
- General entity (s. 2(1)): 25%
- Banks, financial institutions, general insurance, telecom/ISP, money transfer, capital market/securities/merchant banking/brokers, tobacco, alcohol/beer, petroleum (s. 2(2)): 30%
- Cooperatives (s. 2(3)): municipality 5%, sub-metropolitan 7%, metropolitan 10%; savings & credit cooperatives: 10% / 15% / 20%
- Public trust schools and colleges (s. 2(3kha)): 20%
- Foreign permanent establishment repatriated income (s. 2(6)): 5%
- Section 70 non-resident shipping/air/telecom (s. 2(7)): 5% (or 2% when not departing Nepal to another foreign country)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NP_cit_rates_2083'
URL = 'https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%A8%E0%A4%BF%E0%A4%95%E0%A4%BE%E0%A4%AF%E0%A4%95%E0%A5%8B%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%86%E0%A4%AF%E0%A4%95%E0%A4%B0%E0%A4%95%E0%A5%8B%20%E0%A4%A6%E0%A4%B0_samwtnj.pdf'

META = {
    'id': ID,
    'country': 'NP',
    'tax': 'corporate income tax (entities, Schedule 1 s. 2)',
    'tax_year': '2083-84 (2026-27)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'NPR',
    'url': URL,
    'headings': {'1200': 'corporate income tax (general entity, Schedule 1 s. 2(1))'},
    'families': [{'name': 'general_entity', 'income_key': 'profit', 'case': {'kind': 'company'}}],
    'extra_inputs': {
        'sector': 'special 30% (bank/finance/insurance/telecom/tobacco/alcohol/petroleum); public trust school/college 20%; cooperative 5%/7%/10% or savings/credit 10%/15%/20%; foreign PE repatriation 5%; s.70 non-resident 5%/2%',
    },
    'law_urls': [URL],
    'law_keywords': ['2083/084', 'Schedule 1', '25%', '30%', 'cooperative'],
    'note': 'Official IRD Nepal corporate rate table for FY 2083/084 (2026-27); general entity 25% compared against model.',
}

INPUTS = {'taxable income (profit)': 'profit'}
PROFITS = [100_000, 500_000, 1_000_000, 2_500_000, 5_000_000, 10_000_000, 25_000_000, 50_000_000, 100_000_000, 500_000_000]


def points():
    return F.number([F.pt('general_entity', {'kind': 'company', 'profit': p, 'turnover': p * 5}, p, {'1200': p * 0.25}) for p in PROFITS])


def extra_points():
    out = []
    for label, rate in [
        ('special_sector_30pct', 0.30),
        ('public_trust_school_20pct', 0.20),
        ('cooperative_municipality_5pct', 0.05),
        ('cooperative_submetro_7pct', 0.07),
        ('cooperative_metro_10pct', 0.10),
        ('savings_coop_municipality_10pct', 0.10),
        ('savings_coop_submetro_15pct', 0.15),
        ('savings_coop_metro_20pct', 0.20),
        ('foreign_pe_repatriation_5pct', 0.05),
        ('non_resident_s70_5pct', 0.05),
        ('non_resident_s70_domestic_2pct', 0.02),
    ]:
        for p in PROFITS:
            out.append(F.pt(label, {'kind': 'company', 'profit': p, 'turnover': p * 5, 'extra': {'sector': label}}, p, {'1200': p * rate}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
