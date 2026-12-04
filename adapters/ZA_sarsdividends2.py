"""South Africa: SARS Dividends Tax Tables — Summary of DTA Rates — Rest of the World (Version 9, June 2023).
Official URL: https://www.sars.gov.za/dividends-tax-tables-summary-of-dta-rates-rest-of-the-world/
Archived copy (official page, copy of 2026-08-07):
  https://www.sars.gov.za/wp-content/uploads/Docs/DividendsTax/Dividends-Tax-Tables-Summary-of-DTA-rates-Rest-of-the-World.pdf
Fixed-point adapter covering the domestic 20% rate (Income Tax Act s 64E(1)) and all 55 Rest-of-the-World
Double Taxation Agreement dividend withholding rates printed in the SARS summary table.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ZA_sarsdividends2'
ORIG_URL = 'https://www.sars.gov.za/dividends-tax-tables-summary-of-dta-rates-rest-of-the-world/'
ARCHIVE_URL = 'https://www.sars.gov.za/wp-content/uploads/Docs/DividendsTax/Dividends-Tax-Tables-Summary-of-DTA-rates-Rest-of-the-World.pdf'
HEADING = '1100:Dividends tax on dividends received by i'

META = {
    'id': ID,
    'country': 'ZA',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Dividends tax (domestic 20% and Rest-of-the-World DTA withholding rates)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'ZAR',
    'headings': {
        HEADING: 'Dividends tax on dividends received by individuals (20% domestic / DTA rate, ZAR)',
    },
    'families': [
        {'name': 'domestic_individual_20pct', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
        {'name': 'dta_row_non_qualifying', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
        {'name': 'dta_row_qualifying_company', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
        {'name': 'dta_row_government', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
    ],
}

# All 55 Rest-of-the-World DTA countries from SARS Version 9 PDF (archived 20260807224334):
# (slug, rate_pct, family, treaty_note)
DTA_RATES = [
    ('australia_co10', 5.0, 'dta_row_qualifying_company', 'Australia DTA art 10(2)(a): 5% (>=10% voting)'),
    ('australia_other', 15.0, 'dta_row_non_qualifying', 'Australia DTA art 10(2)(b): 15%'),
    ('austria_co25', 5.0, 'dta_row_qualifying_company', 'Austria DTA art 10(2)(a): 5% (>=25% capital)'),
    ('austria_other', 15.0, 'dta_row_non_qualifying', 'Austria DTA art 10(2)(b): 15%'),
    ('belarus_co25', 5.0, 'dta_row_qualifying_company', 'Belarus DTA art 10(2)(a): 5% (>=25% capital)'),
    ('belarus_other', 15.0, 'dta_row_non_qualifying', 'Belarus DTA art 10(2)(b): 15%'),
    ('belgium_co25', 5.0, 'dta_row_qualifying_company', 'Belgium DTA art 10(2)(a): 5% (>=25% capital)'),
    ('belgium_other', 15.0, 'dta_row_non_qualifying', 'Belgium DTA art 10(2)(b): 15%'),
    ('brazil_co25', 10.0, 'dta_row_qualifying_company', 'Brazil DTA art 10(2)(a): 10% (>=25% capital)'),
    ('brazil_other', 15.0, 'dta_row_non_qualifying', 'Brazil DTA art 10(2)(b): 15%'),
    ('bulgaria_co25', 5.0, 'dta_row_qualifying_company', 'Bulgaria DTA art 10(2)(a): 5% (>=25% capital)'),
    ('bulgaria_other', 15.0, 'dta_row_non_qualifying', 'Bulgaria DTA art 10(2)(b): 15%'),
    ('canada_co10', 5.0, 'dta_row_qualifying_company', 'Canada DTA art 10(2)(a): 5% (>=10% capital)'),
    ('canada_other', 15.0, 'dta_row_non_qualifying', 'Canada DTA art 10(2)(b): 15%'),
    ('chile_co25', 5.0, 'dta_row_qualifying_company', 'Chile DTA art 10(2)(a): 5% (>=25% capital)'),
    ('chile_other', 15.0, 'dta_row_non_qualifying', 'Chile DTA art 10(2)(b): 15%'),
    ('china_all', 5.0, 'dta_row_non_qualifying', 'China DTA art 10(2): 5% all beneficial owners'),
    ('croatia_co25', 5.0, 'dta_row_qualifying_company', 'Croatia DTA art 10(2)(a): 5% (>=25% capital)'),
    ('croatia_other', 10.0, 'dta_row_non_qualifying', 'Croatia DTA art 10(2)(b): 10%'),
    ('cyprus_co10', 5.0, 'dta_row_qualifying_company', 'Cyprus DTA art 10(2)(a): 5% (>=10% capital)'),
    ('cyprus_other', 10.0, 'dta_row_non_qualifying', 'Cyprus DTA art 10(2)(b): 10%'),
    ('czech_co25', 5.0, 'dta_row_qualifying_company', 'Czech Republic DTA art 10(2)(a): 5% (>=25% capital)'),
    ('czech_other', 15.0, 'dta_row_non_qualifying', 'Czech Republic DTA art 10(2)(b): 15%'),
    ('denmark_co25', 5.0, 'dta_row_qualifying_company', 'Denmark DTA art 10(2)(a): 5% (>=25% capital)'),
    ('denmark_other', 15.0, 'dta_row_non_qualifying', 'Denmark DTA art 10(2)(b): 15%'),
    ('finland_co10', 5.0, 'dta_row_qualifying_company', 'Finland DTA art 10(1): 5% (>=10% capital)'),
    ('finland_other', 15.0, 'dta_row_non_qualifying', 'Finland DTA art 10(1): 15%'),
    ('france_co10', 5.0, 'dta_row_qualifying_company', 'France DTA art 10(2)(a): 5% (>=10% capital)'),
    ('france_other', 15.0, 'dta_row_non_qualifying', 'France DTA art 10(2)(b): 15%'),
    ('germany_co25', 7.5, 'dta_row_qualifying_company', 'Germany DTA art 7(2): 7.5% (>=25% voting)'),
    ('germany_other', 15.0, 'dta_row_non_qualifying', 'Germany DTA art 7(2): 15%'),
    ('greece_co25', 5.0, 'dta_row_qualifying_company', 'Greece DTA art 10(2)(a): 5% (>=25% capital)'),
    ('greece_other', 15.0, 'dta_row_non_qualifying', 'Greece DTA art 10(2)(b): 15%'),
    ('hong_kong_co10', 5.0, 'dta_row_qualifying_company', 'Hong Kong DTA art 10(2)(a): 5% (>=10% capital)'),
    ('hong_kong_other', 10.0, 'dta_row_non_qualifying', 'Hong Kong DTA art 10(2)(b): 10%'),
    ('hungary_co25', 5.0, 'dta_row_qualifying_company', 'Hungary DTA art 10(2)(a): 5% (>=25% capital)'),
    ('hungary_other', 15.0, 'dta_row_non_qualifying', 'Hungary DTA art 10(2)(b): 15%'),
    ('india_all', 10.0, 'dta_row_non_qualifying', 'India DTA art 10(2): 10% all beneficial owners'),
    ('indonesia_co10', 10.0, 'dta_row_qualifying_company', 'Indonesia DTA art 10(2)(a): 10% (>=10% capital)'),
    ('indonesia_other', 15.0, 'dta_row_non_qualifying', 'Indonesia DTA art 10(2)(b): 15%'),
    ('iran_all', 10.0, 'dta_row_non_qualifying', 'Iran DTA art 10(2): 10% all beneficial owners'),
    ('ireland_co10', 5.0, 'dta_row_qualifying_company', 'Ireland DTA art 10(2)(a): 5% (>=10% capital)'),
    ('ireland_other', 10.0, 'dta_row_non_qualifying', 'Ireland DTA art 10(2)(b): 10%'),
    ('israel_all', 20.0, 'dta_row_non_qualifying', 'Israel DTA art 10(2): 25% max, capped at 20% domestic s 64E(1)'),
    ('italy_co25', 5.0, 'dta_row_qualifying_company', 'Italy DTA art 10(2)(a): 5% (>=25% capital)'),
    ('italy_other', 15.0, 'dta_row_non_qualifying', 'Italy DTA art 10(2)(b): 15%'),
    ('japan_co25', 5.0, 'dta_row_qualifying_company', 'Japan DTA art 10(2)(a): 5% (>=25% voting)'),
    ('japan_other', 15.0, 'dta_row_non_qualifying', 'Japan DTA art 10(2)(b): 15%'),
    ('korea_co25', 5.0, 'dta_row_qualifying_company', 'Korea DTA art 10(2)(a): 5% (>=25% capital)'),
    ('korea_other', 15.0, 'dta_row_non_qualifying', 'Korea DTA art 10(2)(b): 15%'),
    ('kuwait_all', 0.0, 'dta_row_government', 'Kuwait DTA art 10(1): 0% (no payor-state right to tax)'),
    ('luxembourg_co25', 5.0, 'dta_row_qualifying_company', 'Luxembourg DTA art 10(2)(a): 5% (>=25% capital)'),
    ('luxembourg_other', 15.0, 'dta_row_non_qualifying', 'Luxembourg DTA art 10(2)(b): 15%'),
    ('malaysia_co25', 5.0, 'dta_row_qualifying_company', 'Malaysia DTA art 10(2)(a): 5% (>=25% capital)'),
    ('malaysia_other', 10.0, 'dta_row_non_qualifying', 'Malaysia DTA art 10(2)(b): 10%'),
    ('malta_co10', 5.0, 'dta_row_qualifying_company', 'Malta DTA art 10(2)(a): 5% (>=10% capital)'),
    ('malta_other', 10.0, 'dta_row_non_qualifying', 'Malta DTA art 10(2)(b): 10%'),
    ('mexico_co10', 5.0, 'dta_row_qualifying_company', 'Mexico DTA art 10(2)(a): 5% (>=10% capital)'),
    ('mexico_other', 10.0, 'dta_row_non_qualifying', 'Mexico DTA art 10(2)(b): 10%'),
    ('netherlands_co10', 5.0, 'dta_row_qualifying_company', 'Netherlands DTA art 10(2)(a): 5% (>=10% capital)'),
    ('netherlands_other', 10.0, 'dta_row_non_qualifying', 'Netherlands DTA art 10(2)(b): 10%'),
    ('new_zealand_co25', 5.0, 'dta_row_qualifying_company', 'New Zealand DTA art 10(2)(a): 5% (>=25% capital)'),
    ('new_zealand_other', 15.0, 'dta_row_non_qualifying', 'New Zealand DTA art 10(2)(b): 15%'),
    ('norway_co25', 5.0, 'dta_row_qualifying_company', 'Norway DTA art 10(2)(a): 5% (>=25% capital)'),
    ('norway_other', 15.0, 'dta_row_non_qualifying', 'Norway DTA art 10(2)(b): 15%'),
    ('oman_govt', 0.0, 'dta_row_government', 'Oman DTA art 10: 0% paid to Government'),
    ('oman_co10', 5.0, 'dta_row_qualifying_company', 'Oman DTA art 10(2)(a): 5% (>=10% capital)'),
    ('oman_other', 10.0, 'dta_row_non_qualifying', 'Oman DTA art 10(2)(b): 10%'),
    ('pakistan_co10', 10.0, 'dta_row_qualifying_company', 'Pakistan DTA art 10(2)(a): 10% (>=10% capital)'),
    ('pakistan_other', 15.0, 'dta_row_non_qualifying', 'Pakistan DTA art 10(2)(b): 15%'),
    ('poland_co25', 5.0, 'dta_row_qualifying_company', 'Poland DTA art 10(2)(a): 5% (>=25% capital)'),
    ('poland_other', 15.0, 'dta_row_non_qualifying', 'Poland DTA art 10(2)(b): 15%'),
    ('portugal_co25', 10.0, 'dta_row_qualifying_company', 'Portugal DTA art 10(2)(a): 10% (>=25% capital)'),
    ('portugal_other', 15.0, 'dta_row_non_qualifying', 'Portugal DTA art 10(2)(b): 15%'),
    ('qatar_govt', 0.0, 'dta_row_government', 'Qatar DTA art 10: 0% paid to Government'),
    ('qatar_co10', 5.0, 'dta_row_qualifying_company', 'Qatar DTA art 10(2)(a): 5% (>=10% capital)'),
    ('qatar_other', 10.0, 'dta_row_non_qualifying', 'Qatar DTA art 10(2)(b): 10%'),
    ('romania_all', 15.0, 'dta_row_non_qualifying', 'Romania DTA art 10(2): 15% all beneficial owners'),
    ('russia_co30', 10.0, 'dta_row_qualifying_company', 'Russia DTA art 10(2)(a): 10% (>=30% capital)'),
    ('russia_other', 15.0, 'dta_row_non_qualifying', 'Russia DTA art 10(2)(b): 15%'),
    ('saudi_arabia_govt', 0.0, 'dta_row_government', 'Saudi Arabia DTA art 10: 0% derived by Government'),
    ('saudi_arabia_co10', 5.0, 'dta_row_qualifying_company', 'Saudi Arabia DTA art 10(2)(a): 5% (>=10% capital)'),
    ('saudi_arabia_other', 10.0, 'dta_row_non_qualifying', 'Saudi Arabia DTA art 10(2)(b): 10%'),
    ('singapore_govt', 0.0, 'dta_row_government', 'Singapore DTA art 10: 0% paid to Government'),
    ('singapore_co10', 5.0, 'dta_row_qualifying_company', 'Singapore DTA art 10(2)(a): 5% (>=10% capital)'),
    ('singapore_other', 10.0, 'dta_row_non_qualifying', 'Singapore DTA art 10(2)(b): 10%'),
    ('slovakia_co25', 5.0, 'dta_row_qualifying_company', 'Slovak Republic DTA art 10(2)(a): 5% (>=25% capital)'),
    ('slovakia_other', 15.0, 'dta_row_non_qualifying', 'Slovak Republic DTA art 10(2)(b): 15%'),
    ('spain_co25', 5.0, 'dta_row_qualifying_company', 'Spain DTA art 10(2)(a): 5% (>=25% capital)'),
    ('spain_other', 15.0, 'dta_row_non_qualifying', 'Spain DTA art 10(2)(b): 15%'),
    ('sweden_co10', 5.0, 'dta_row_qualifying_company', 'Sweden DTA art 10(2)(a): 5% (>=10% capital)'),
    ('sweden_other', 15.0, 'dta_row_non_qualifying', 'Sweden DTA art 10(2)(b): 15%'),
    ('switzerland_co20', 5.0, 'dta_row_qualifying_company', 'Switzerland DTA art 10(2)(a): 5% (>=20% capital)'),
    ('switzerland_other', 15.0, 'dta_row_non_qualifying', 'Switzerland DTA art 10(2)(b): 15%'),
    ('taiwan_co10', 5.0, 'dta_row_qualifying_company', 'Taiwan DTA art 10(2)(a): 5% (>=10% capital)'),
    ('taiwan_other', 15.0, 'dta_row_non_qualifying', 'Taiwan DTA art 10(2)(b): 15%'),
    ('thailand_co25', 10.0, 'dta_row_qualifying_company', 'Thailand DTA art 10(2)(a): 10% (>=25% capital)'),
    ('thailand_other', 15.0, 'dta_row_non_qualifying', 'Thailand DTA art 10(2)(b): 15%'),
    ('turkey_co25', 10.0, 'dta_row_qualifying_company', 'Turkey DTA art 10(2)(a): 10% (>=25% capital)'),
    ('turkey_other', 15.0, 'dta_row_non_qualifying', 'Turkey DTA art 10(2)(b): 15%'),
    ('ukraine_co20', 5.0, 'dta_row_qualifying_company', 'Ukraine DTA art 10(2)(a): 5% (>=20% capital)'),
    ('ukraine_other', 15.0, 'dta_row_non_qualifying', 'Ukraine DTA art 10(2)(b): 15%'),
    ('uae_govt', 0.0, 'dta_row_government', 'UAE DTA art 28(1): 0% paid to Government'),
    ('uae_co10', 5.0, 'dta_row_qualifying_company', 'UAE DTA art 10(2)(a): 5% (>=10% capital)'),
    ('uae_other', 10.0, 'dta_row_non_qualifying', 'UAE DTA art 10(2)(b): 10%'),
    ('uk_co10', 5.0, 'dta_row_qualifying_company', 'UK DTA art 10(2)(a): 5% (>=10% capital)'),
    ('uk_property', 15.0, 'dta_row_non_qualifying', 'UK DTA art 10(2)(b): 15% qualifying property dividend'),
    ('uk_other', 10.0, 'dta_row_non_qualifying', 'UK DTA art 10(2)(c): 10%'),
    ('usa_govt', 0.0, 'dta_row_government', 'USA DTA art 10: 0% Contracting State / government'),
    ('usa_co10', 5.0, 'dta_row_qualifying_company', 'USA DTA art 10(2)(a): 5% (>=10% voting)'),
    ('usa_other', 15.0, 'dta_row_non_qualifying', 'USA DTA art 10(2)(b): 15%'),
]


def points(year=2026):
    pts = []
    for amt in (10_000, 50_000, 100_000, 500_000):
        c = {'ext': {'incomes': [{'kind': 'dividend', 'amount': amt}]}}
        pts.append(F.pt('domestic_individual_20pct', c, amt, {HEADING: round(amt * 0.20, 2)}, [],
                        note='Domestic dividends tax rate 20% (s 64E)'))
    amt = 100_000
    for slug, rate, fam, note in DTA_RATES:
        c = {'ext': {'incomes': [{'kind': 'dividend', 'amount': amt, 'treatyRate': rate, 'treatySlug': slug}]}}
        pts.append(F.pt(fam, c, amt, {HEADING: round(amt * rate / 100.0, 2)}, [], note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='DTA-Rest-of-the-World.txt')
