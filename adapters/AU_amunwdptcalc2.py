"""Australia (Queensland): Periodic payroll tax & Mental Health Levy (fixed-point adapter, Route 3).
Original calculator: http://amun.osr.qld.gov.au/sap/osrqld/wd_pt_calc_per (empty 0-byte response).
Official Queensland Revenue Office pages (saved in raw/AU_amunwdptcalc/):
- https://qro.qld.gov.au/payroll-tax/calculate/calculators/ (periodic liability calculator)
- https://qro.qld.gov.au/payroll-tax/calculate/deductions/
  * Monthly periodic deduction: $108,333 reduced by $1 for every $7 of monthly wages over $108,333 (0 at $866,666)
- https://qro.qld.gov.au/payroll-tax/calculate/rates-thresholds/
  * Rate: 4.75% (annual <= $6.5M) or 4.95% (annual > $6.5M)
- https://qro.qld.gov.au/payroll-tax/mental-health-levy/calculating/ (modified 11 Aug 2026):
  * Periodic primary levy: 0.25% on monthly QLD wages above $10,000,000 / 12 ($833,333)
  * Periodic additional levy: 0.50% on monthly QLD wages above $100,000,000 / 12 ($8,333,333)
Scope: Non-grouped, non-regional employer paying uniform monthly wages (annual/12) in Queensland over 12 monthly return periods.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_amunwdptcalc2'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland periodic payroll tax and mental health levy (12 uniform monthly returns)',
    'tax_year': '2025-26',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'http://amun.osr.qld.gov.au/sap/osrqld/wd_pt_calc_per',
    'headings': {'3000': 'Queensland periodic payroll tax and mental health levy (annualised 12x monthly)'},
    'families': [
        {
            'name': 'qld_employer',
            'income_key': 'company.payroll',
            'case': {'kind': 'company', 'company': {'region': 'QLD'}},
        }
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://qro.qld.gov.au/payroll-tax/calculate/deductions/',
        'snapshot': '2026-08-11',
        'note': 'QRO published monthly periodic deduction ($108,333 tapered $1/$7 to $866,666), rates (4.75%/4.95%), and periodic MHL thresholds ($10M/12, $100M/12) (raw/AU_amunwdptcalc/).',
    },
}

INPUTS = {
    'Queensland taxable wages': 'company.payroll',
    'State / jurisdiction': 'company.region',
}

WAGES = [
    500_000,
    1_300_000,
    2_000_000,
    3_500_000,
    5_000_000,
    6_500_000,
    6_500_001,
    8_000_000,
    10_000_000,
    10_400_000,
    15_000_000,
    25_000_000,
    100_000_000,
    120_000_000,
]


def qld_periodic_annualised(annual_wages):
    monthly_w = annual_wages / 12.0
    if monthly_w <= 108_333:
        pt_m = 0.0
    else:
        ded_m = max(0.0, 108_333.0 - (monthly_w - 108_333.0) / 7.0)
        rate = 0.0475 if annual_wages <= 6_500_000 else 0.0495
        pt_m = max(0.0, monthly_w - ded_m) * rate
    mhl_m = max(0.0, monthly_w - (10_000_000.0 / 12.0)) * 0.0025 + max(0.0, monthly_w - (100_000_000.0 / 12.0)) * 0.005
    return round(12.0 * (pt_m + mhl_m), 2)


def points():
    out = []
    breaks = [1_300_000, 6_500_000, 10_000_000, 10_400_000, 100_000_000]
    for w in WAGES:
        case = {'kind': 'company', 'company': {'payroll': w, 'region': 'QLD'}}
        out.append(F.pt('qld_employer', case, w, {'3000': qld_periodic_annualised(w)}, breaks))
    return F.number(out)


run = F.runner(ID, points, raw_name='raw/AU_amunwdptcalc/qro.qld.gov.au_payroll-tax_calculate_deductions_.html')


def snap(x):
    return round(x, 2)
