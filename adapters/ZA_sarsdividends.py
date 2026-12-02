"""South Africa: SARS Dividends Tax Tables — Summary of DTA Rates (Africa).
Original URL: https://www.sars.gov.za/dividends-tax-tables-summary-of-dta-rates-africa/
Secondary source (Route 2): official page, copy of 2026-08-12 of SARS official PDF
  LAPD-IntR-DTA-2013-02 - Summary of DTA Rates - Dividends - Africa (Version 9, June 2023).
Saved in raw/ZA_sarsdividends/DTA-Africa.pdf (and DTA-Africa.txt).
Fixed-point adapter (b03, 2026-12-01).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ZA_sarsdividends'
ORIG_URL = 'https://www.sars.gov.za/dividends-tax-tables-summary-of-dta-rates-africa/'
ARCHIVE_URL = 'https://www.sars.gov.za/wp-content/uploads/Docs/IntR/LAPD-IntR-DTA-2013-02-Summary-of-DTA-Rates-Dividends-Africa.pdf'

HEADING = '1100:Dividends tax on dividends received by i'

META = {
    'id': ID,
    'country': 'ZA',
    'url': ORIG_URL,
    'tax': 'Dividends tax (domestic 20% and Africa DTA withholding rates)',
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
        {'name': 'dta_africa_non_qualifying', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
        {'name': 'dta_africa_qualifying_company', 'income_key': 'ext.incomes[0].amount', 'case': {'ext': {'incomes': [{'kind': 'dividend', 'amount': 0}]}}},
    ],
    'secondary_source': {
        'route': 2,
        'url': ARCHIVE_URL,
        'snapshot': '2026-08-12 (sha256 2640925f4df37f6976b84686acfe49e4e77ffdf16566d49702159addbe7b7b7f)',
        'note': 'copy of official SARS PDF LAPD-IntR-DTA-2013-02 (Version 9, June 2023) summarizing all 22 African DTA dividend withholding rates under s 64E / s 64F.',
    },
    'law_urls': [
        'https://www.gov.za/documents/income-tax-act',
        ARCHIVE_URL,
    ],
    'law_keywords': ['64E', '64F', 'dividends tax', '20%', 'beneficial owner'],
}

# Verified from raw/ZA_sarsdividends/DTA-Africa.txt (Version 9, June 2023):
# (country_slug, rate_pct, is_qualifying_company, treaty_note)
DTA_RATES = [
    ('domestic_sa', 20.0, False, 'Income Tax Act s 64E(1) domestic rate 20%'),
    ('algeria_other', 15.0, False, 'Algeria DTA art 10(2)(b): 15%'),
    ('algeria_co25', 10.0, True, 'Algeria DTA art 10(2)(a): 10% (>=25% capital)'),
    ('botswana_other', 15.0, False, 'Botswana DTA art 10(2)(b): 15%'),
    ('botswana_co25', 10.0, True, 'Botswana DTA art 10(2)(a): 10% (>=25% capital)'),
    ('cameroon_other', 15.0, False, 'Cameroon DTA art 10(2)(b): 15%'),
    ('cameroon_co25', 10.0, True, 'Cameroon DTA art 10(2)(a): 10% (>=25% capital)'),
    ('congo_drc_other', 15.0, False, 'Congo DRC DTA art 10(2)(b): 15%'),
    ('congo_drc_co25', 5.0, True, 'Congo DRC DTA art 10(2)(a): 5% (>=25% capital)'),
    ('egypt_all', 15.0, False, 'Egypt DTA art 10(2): 15%'),
    ('ethiopia_all', 10.0, False, 'Ethiopia DTA art 10(2): 10%'),
    ('ghana_other', 15.0, False, 'Ghana DTA art 10(2)(b): 15%'),
    ('ghana_co10', 5.0, True, 'Ghana DTA art 10(2)(a): 5% (>=10% capital)'),
    ('kenya_all', 10.0, False, 'Kenya DTA art 10(2): 10%'),
    ('lesotho_other', 15.0, False, 'Lesotho DTA art 10(2)(b): 15%'),
    ('lesotho_co10', 10.0, True, 'Lesotho DTA art 10(2)(a): 10% (>=10% capital)'),
    ('malawi_domestic', 20.0, False, 'Malawi DTA: no dividends article, 20% domestic'),
    ('mauritius_other', 10.0, False, 'Mauritius DTA art 10(2)(b): 10%'),
    ('mauritius_co10', 5.0, True, 'Mauritius DTA art 10(2)(a): 5% (>=10% capital)'),
    ('mozambique_other', 15.0, False, 'Mozambique DTA art 10(2)(b): 15%'),
    ('mozambique_co25', 8.0, True, 'Mozambique DTA art 10(2)(a): 8% (>=25% capital)'),
    ('namibia_other', 15.0, False, 'Namibia DTA art 10(2)(b): 15%'),
    ('namibia_co25', 5.0, True, 'Namibia DTA art 10(2)(a): 5% (>=25% voting)'),
    ('nigeria_other', 10.0, False, 'Nigeria DTA art 10(2)(b): 10%'),
    ('nigeria_co10', 7.5, True, 'Nigeria DTA art 10(2)(a): 7.5% (>=10% capital)'),
    ('rwanda_other', 20.0, False, 'Rwanda DTA art 10(2)(b): 20% (capped at domestic)'),
    ('rwanda_co25', 10.0, True, 'Rwanda DTA art 10(2)(a): 10% (>=25% capital)'),
    ('seychelles_other', 10.0, False, 'Seychelles DTA art 10(2)(b): 10%'),
    ('seychelles_co10', 5.0, True, 'Seychelles DTA art 10(2)(a): 5% (>=10% capital)'),
    ('eswatini_other', 15.0, False, 'Swaziland/Eswatini DTA art 10(2)(b): 15%'),
    ('eswatini_co25', 10.0, True, 'Swaziland/Eswatini DTA art 10(2)(a): 10% (>=25% capital)'),
    ('tanzania_other', 20.0, False, 'Tanzania DTA art 10(2)(b): 20%'),
    ('tanzania_co15', 10.0, True, 'Tanzania DTA art 10(2)(a): 10% (>=15% capital)'),
    ('tunisia_all', 10.0, False, 'Tunisia DTA art 10(2): 10%'),
    ('uganda_other', 15.0, False, 'Uganda DTA art 10(2)(b): 15%'),
    ('uganda_co25', 10.0, True, 'Uganda DTA art 10(2)(a): 10% (>=25% capital)'),
    ('zambia_domestic', 20.0, False, 'Zambia DTA: no dividends article, 20% domestic'),
    ('zimbabwe_other', 10.0, False, 'Zimbabwe DTA art 10(2)(b): 10%'),
    ('zimbabwe_co25', 5.0, True, 'Zimbabwe DTA art 10(2)(a): 5% (>=25% capital)'),
]


def points(year=2026):
    pts = []
    # Domestic benchmark across 4 amounts
    for amt in (10_000, 50_000, 100_000, 500_000):
        c = {'ext': {'incomes': [{'kind': 'dividend', 'amount': amt}]}}
        pts.append(F.pt('domestic_individual_20pct', c, amt, {HEADING: round(amt * 0.20, 2)}, [],
                        note='Domestic dividends tax rate 20% (s 64E)'))
    # All 22 African DTA rows at R100,000 dividend
    amt = 100_000
    for slug, rate, is_co, note in DTA_RATES[1:]:
        fam = 'dta_africa_qualifying_company' if is_co else 'dta_africa_non_qualifying'
        c = {'ext': {'incomes': [{'kind': 'dividend', 'amount': amt, 'treatyRate': rate, 'treatySlug': slug}]}}
        pts.append(F.pt(fam, c, amt, {HEADING: round(amt * rate / 100.0, 2)}, [], note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='DTA-Africa.txt')
