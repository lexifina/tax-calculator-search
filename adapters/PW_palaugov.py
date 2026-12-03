"""Palau: Gross Revenue Tax on non-PGST-registered businesses (2026, 40 PNC §§ 1298–1299).

Fixed-point official secondary source adapter replacing
https://www.palaugov.pw/wp-content/uploads/Tax-200-Gross-Revenue-Quarterly-Tax-Return-Form.pdf.

Official 2026 secondary sources (held verified copies excerpted in raw/PW_palaugov/source.txt):
  1. Palau National Code (PNC) Title 40 — Revenue and Taxation, consolidated through RPPL 12-8,
     "Current as of 11/03/2026"
     (held copy: held copy palaulaw-title40-through-rppl-12-8.pdf (not in this repository),
      SHA-256: 096341be1f02578873d7ea2da9207677edd934094cb8973e8297c2fdc7ef70ad):
     - 40 PNC § 1298: Every non-PGST-registered person engaging in business with annual gross
       income exceeding $50,000 pays 4% of gross revenues after subtracting 100% of resident
       citizen salaries and up to $5,000/quarter ($20,000/year) of resident/nonresident worker
       salaries.
     - 40 PNC § 1299(a)(1)(C): From January 1, 2026 to December 31, 2026, an employer may
       subtract 150% of salaries of citizen employees with Palau Community College vocational
       certificates (in lieu of the § 1298 citizen salary subtraction).
  2. Held official Form Tax-200 (Gross Revenue Quarterly Tax Return Form):
     held copy Tax-200-Gross-Revenue-Quarterly-Tax-Return-Form.pdf (not in this repository)
     (SHA-256: 5b658bcb9a91d0462fb506e1f364f16b412cfadf00a58035793f93d3077a871f).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PW_palaugov'


def _load_params():
    path = os.path.join(F.raw_dir(ID), 'source.txt')
    text = re.sub(r'\s+', ' ', open(path, encoding='utf-8').read())
    m_thr = re.search(r'annual gross income exceeding fifty thousand dollars \(\$([0-9,]+)\)', text)
    m_rate = re.search(r'tax of four percent \((\d+)%\) of the gross revenues', text)
    m_2026 = re.search(r'From January 1, 2026 to December 31, 2026, an employer may subtract an amount that is one hundred fifty percent \((\d+)%\)', text)
    if not all([m_thr, m_rate, m_2026]):
        raise RuntimeError('Could not verify 40 PNC §§ 1298–1299 figures from raw/PW_palaugov/source.txt')
    return {
        'threshold': float(m_thr.group(1).replace(',', '')),
        'rate': float(m_rate.group(1)) / 100.0,
        'skilled_2026': float(m_2026.group(1)) / 100.0,
    }


P = _load_params()


def _grt(annual_gross: int, taxable_rev: int) -> float:
    if annual_gross <= P['threshold'] or taxable_rev <= 0:
        return 0.0
    return round(taxable_rev * P['rate'], 2)


META = {
    'id': ID,
    'country': 'PW',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Gross Revenue Tax on non-PGST-registered businesses (40 PNC §§ 1298–1299, 2026)',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'families': [
        {'name': 'grt_no_deductions', 'income_key': 'turnover', 'case': {'kind': 'company', 'profit': 0}},
        {'name': 'grt_with_wage_deductions', 'income_key': 'turnover', 'case': {'kind': 'company', 'profit': 0}},
    ],
    'headings': {
        '1200': 'Annual Gross Revenue Tax (4% on taxable gross revenue when annual gross > USD 50,000)',
    },
    'url': 'https://www.palaugov.pw/wp-content/uploads/Tax-200-Gross-Revenue-Quarterly-Tax-Return-Form.pdf',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.palaugov.pw/',
        'snapshot': 'Palau National Code Title 40 through RPPL 12-8 (Current as of 11/03/2026), §§ 1298–1299 + Form Tax-200',
        'note': 'Held official PNC Title 40 copy and Form Tax-200 excerpted in raw/PW_palaugov/source.txt.',
    },
}

INPUTS = {
    'annual gross revenue (USD)': 'company.pwGrtAnnualGrossRevenue',
    'taxable gross revenue after §§ 1298–1299 wage subtractions (USD)': 'company.pwGrtTaxableRevenue',
    'PGST registered (False for GRT)': 'company.pwPgstRegistered',
}


def points():
    pts = []
    edges = [50000]
    for gross in [20000, 50000, 50025, 75000, 100000, 200000, 300000]:
        pts.append(
            F.pt(
                'grt_no_deductions',
                {
                    'kind': 'company',
                    'profit': 0,
                    'turnover': gross,
                    'company': {
                        'pwPgstRegistered': False,
                        'pwGrtAnnualGrossRevenue': gross,
                        'pwGrtTaxableRevenue': gross,
                    },
                },
                gross,
                {'1200': _grt(gross, gross)},
                edges=edges,
                note=f'40 PNC § 1298 annual gross USD {gross}, no wage deductions',
            )
        )
    ded_cases = [
        (80000, 60000, 'gross 80k minus 20k max nonresident/resident worker cap (§ 1298)'),
        (120000, 80000, 'gross 120k minus 40k citizen salaries (§ 1298)'),
        (150000, 90000, 'gross 150k minus 40k citizen + 20k worker salaries (§ 1298)'),
        (200000, 155000, 'gross 200k minus 150% of 30k skilled citizen wages = 45k (2026 § 1299(a)(1)(C))'),
        (100000, 0, 'gross 100k minus >=100k citizen salaries -> taxable 0 (§ 1298)'),
    ]
    for gross, taxable, desc in ded_cases:
        pts.append(
            F.pt(
                'grt_with_wage_deductions',
                {
                    'kind': 'company',
                    'profit': 0,
                    'turnover': gross,
                    'company': {
                        'pwPgstRegistered': False,
                        'pwGrtAnnualGrossRevenue': gross,
                        'pwGrtTaxableRevenue': taxable,
                    },
                },
                gross,
                {'1200': _grt(gross, taxable)},
                edges=edges,
                note=desc,
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
