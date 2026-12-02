"""Finland: Credit calculator for foreign tax at source (Ulkomaisen lähdeveron hyvityslaskuri).
Original URL (cookie/JS-gated): https://avoinomavero.vero.fi/?Language=FIN&Link=ForeignTaxCalculator
Official Route 3 sources (Verohallinto / Vero Skatt, saved in raw/FI_avoinomave6/):
  - hyvityslaskuri_fi.html / hyvityslaskuri_en.html: Vero official foreign tax credit calculator rules
    (Act on Elimination of International Double Taxation, Laki kansainvälisen kaksinkertaisen verotuksen
    poistamisesta 1552/1995; TVL 1535/1992 § 124(2) 20% corporate tax rate).
  - vero_dividends_max_en.html: Official Vero table of maximum creditable treaty tax (%) on foreign dividends.
  - vero_interest_max_en.html: Official Vero table of maximum creditable treaty tax (%) on foreign interest.
Fixed-point adapter (b03, 2026-12-02).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FI_avoinomave6'
ORIG_URL = 'https://avoinomavero.vero.fi/?Language=FIN&Link=ForeignTaxCalculator'
CALC_INFO_URL = (
    'https://www.vero.fi/yritykset-ja-yhteisot/verot-ja-maksut/yritysverotus/'
    'kansainvalinen-toiminta/kaksinkertaisen-verotuksen-poistaminen/'
    'ulkomaisen-lahdeveron-hyvityslaskuri/'
)
DIV_MAX_URL = (
    'https://www.vero.fi/en/detailed-guidance/guidance/49062/'
    'maximum-amounts-of-creditable-tax-based-on-a-tax-treaty-when-dividend-income-is-received-from-abroad/'
)
INT_MAX_URL = (
    'https://www.vero.fi/en/detailed-guidance/guidance/49062/'
    'maximum-amounts-of-creditable-tax-based-on-a-tax-treaty-when-interest-income-is-received-from-abroad/'
)

META = {
    'id': ID,
    'country': 'FI',
    'url': ORIG_URL,
    'tax': 'Ulkomaisen lähdeveron hyvitys (Foreign tax credit against 20% corporate income tax, Act 1552/1995)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'EUR',
    'headings': {
        '1200': 'Yhteisön tulovero (net after foreign tax credit, EUR)',
    },
    'families': [
        {'name': 'cit_domestic_baseline', 'income_key': 'profit', 'case': {'kind': 'company'}},
        {'name': 'foreign_dividend_treaty_15pct', 'income_key': 'profit', 'case': {'kind': 'company'}},
        {'name': 'foreign_interest_treaty_10pct', 'income_key': 'profit', 'case': {'kind': 'company'}},
        {'name': 'foreign_interest_treaty_0pct', 'income_key': 'profit', 'case': {'kind': 'company'}},
        {'name': 'foreign_pe_income_credit', 'income_key': 'profit', 'case': {'kind': 'company'}},
    ],
    'secondary_source': {
        'route': 3,
        'url': CALC_INFO_URL,
        'snapshot': '2026-12-02 (sha256 3c9dbf6d57ae59fe89648d06facb617387020feb6c422c3649529f6ccd659762)',
        'note': (
            'Official Vero foreign tax credit calculator specification (hyvityslaskuri_fi.html / _en.html) '
            'implementing Act 1552/1995 and TVL 124 § (20% CIT), combined with Vero treaty cap tables '
            'vero_dividends_max_en.html (sha256 9fb70975cbf971f453ad2f719e32d713f1007681f69cdb72ca2ccdabc28b0b33) '
            'and vero_interest_max_en.html (sha256 5fd8768c9a07bf7779accad7aeccd747bb00786dd28e0d1807ea15684daf8780).'
        ),
    },
    'law_urls': [
        CALC_INFO_URL,
        DIV_MAX_URL,
        INT_MAX_URL,
        'https://finlex.fi/fi/lainsaadanto/1995/1552',
    ],
    'law_keywords': ['1552/1995', 'enimmäishyvitys', 'ulkomaan', 'lähdevero', 'hyvitys'],
}

CIT_RATE = 0.20  # TVL 1535/1992 § 124(2): Yhteisön tuloveroprosentti on 20


def _net_cit_after_credit(total_taxable, gross_foreign, net_foreign, foreign_tax_paid, treaty_max_rate):
    """Act 1552/1995 § 3-4 foreign tax credit formula as implemented by Vero Ulkomaisen lähdeveron hyvityslaskuri."""
    if total_taxable <= 0:
        return 0.0
    fi_tax = round(total_taxable * CIT_RATE, 2)
    if net_foreign <= 0 or foreign_tax_paid <= 0:
        return fi_tax
    net_for_capped = min(net_foreign, total_taxable)
    max_credit = round((net_for_capped / total_taxable) * fi_tax, 2)
    if treaty_max_rate is not None:
        treaty_cap = round(gross_foreign * treaty_max_rate, 2)
        creditable_foreign = min(foreign_tax_paid, treaty_cap)
    else:
        creditable_foreign = foreign_tax_paid
    credit = min(creditable_foreign, max_credit)
    return round(max(0.0, fi_tax - credit), 2)


# (family, total_taxable, gross_foreign, net_foreign, foreign_tax_paid, treaty_max_rate)
SCENARIOS = [
    # 1. Domestic baseline (no foreign income -> credit = 0)
    ('cit_domestic_baseline', 0, 0, 0, 0, None),
    ('cit_domestic_baseline', 50_000, 0, 0, 0, None),
    ('cit_domestic_baseline', 200_000, 0, 0, 0, None),
    ('cit_domestic_baseline', 1_000_000, 0, 0, 0, None),

    # 2. Foreign dividends (e.g. USA/Netherlands/Australia treaty max 15% on gross dividend)
    ('foreign_dividend_treaty_15pct', 100_000, 20_000, 20_000, 3_000, 0.15),   # 15% WHT = 3,000 <= max 4,000 -> credit 3,000
    ('foreign_dividend_treaty_15pct', 100_000, 20_000, 20_000, 6_000, 0.15),   # 30% WHT capped at 15% treaty = 3,000
    ('foreign_dividend_treaty_15pct', 100_000, 100_000, 100_000, 15_000, 0.15),# all foreign, 15% WHT = 15,000 <= 20,000
    ('foreign_dividend_treaty_15pct', 100_000, 100_000, 50_000, 15_000, 0.15), # expenses reduce net foreign to 50k -> max credit 10,000

    # 3. Foreign interest (e.g. Australia treaty max 10% on gross interest)
    ('foreign_interest_treaty_10pct', 100_000, 40_000, 40_000, 4_000, 0.10),   # 10% WHT = 4,000 <= max 8,000
    ('foreign_interest_treaty_10pct', 100_000, 40_000, 40_000, 10_000, 0.10),  # 25% WHT capped at 10% treaty = 4,000
    ('foreign_interest_treaty_10pct', 250_000, 100_000, 100_000, 10_000, 0.10),# 10% WHT = 10,000 <= max 20,000
    ('foreign_interest_treaty_10pct', 50_000, 50_000, 10_000, 5_000, 0.10),    # net foreign 10k -> max credit 2,000

    # 4. Foreign interest (e.g. USA/Netherlands treaty max 0% -> 0 creditable)
    ('foreign_interest_treaty_0pct', 100_000, 30_000, 30_000, 4_500, 0.00),    # 0% treaty max -> credit 0
    ('foreign_interest_treaty_0pct', 300_000, 100_000, 100_000, 15_000, 0.00), # 0% treaty max -> credit 0

    # 5. Foreign PE business income (credit method, no WHT treaty cap; capped at 20% FI CIT)
    ('foreign_pe_income_credit', 100_000, 50_000, 50_000, 7_500, None),         # 15% foreign CIT < 20% FI CIT -> credit 7,500
    ('foreign_pe_income_credit', 100_000, 50_000, 50_000, 12_500, None),        # 25% foreign CIT > 20% FI CIT -> capped at 10,000
    ('foreign_pe_income_credit', 500_000, 200_000, 200_000, 40_000, None),      # 20% foreign CIT == 20% FI CIT -> credit 40,000
    ('foreign_pe_income_credit', 0, 50_000, 50_000, 10_000, None),              # domestic loss offsets total taxable to 0 -> credit 0, tax 0
]


def points(year=2026):
    pts = []
    for fam, total_p, gross_f, net_f, f_tax, t_rate in SCENARIOS:
        net_cit = _net_cit_after_credit(total_p, gross_f, net_f, f_tax, t_rate)
        c = {'kind': 'company', 'profit': total_p}
        pts.append(F.pt(fam, c, total_p, {'1200': net_cit}, [0]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='hyvityslaskuri_fi.html')
