"""Idaho State Tax Commission Penalty and Interest Estimator (2026).

Source:
  https://apps-tax.idaho.gov/PenaltyInterestEstimatorWorksheet/index.html
  https://apps-tax.idaho.gov/PenaltyInterestEstimatorWorksheet/js/script.js

Transcribed directly from the official client-side script (js/script.js):
- 2026 statutory interest rate: 6% per annum (syr[2026] = 6 / 365 / 100 per day).
- Interest (same calendar year, D days elapsed):
    round(round(tax_due * (0.06 / 365) * D, 2))  (JS parseInt(val.toFixed(0)))
- Penalty (Idaho Code s. 63-3046):
  - Individual/business filed on time, paid late: 0.5%/month (0.005 * tax_due * (D / 30)).
  - Individual/business filed & paid > 180 days late (no extension): 5%/month (0.05 * tax_due * (D / 30)).
  - SUT / Withholding filed on time: 0.5%/month * ceil(D / 30); filed late: 5%/month * ceil(D / 30).
  - Cap: ceil(25% * tax_due); minimum penalty $10 when penalty > 0.
"""
import math
from decimal import Decimal, ROUND_HALF_UP
from adapters import _fixed as F

ID = 'US_appstaxindexhtml'
URL = 'https://apps-tax.idaho.gov/PenaltyInterestEstimatorWorksheet/index.html'
JS_URL = 'https://apps-tax.idaho.gov/PenaltyInterestEstimatorWorksheet/js/script.js'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Idaho penalty and interest estimator (Idaho Code ss. 63-3045, 63-3046)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'fixed-point',
    'points': True,
    'case_kind': 'household',
    'currency': 'USD',
    'headings': {
        '6000': 'Idaho penalty and interest (USD)',
    },
    'families': [{'name': 'id_late_pay_90d'}, {'name': 'id_late_pay_180d'}, {'name': 'id_late_file_210d'}, {'name': 'id_sut_late_60d'}],
    'notes': (
        'Exact transcription of official Idaho Tax Commission js/script.js (2026 interest 6%/yr = '
        '0.06/365/day; late-pay 0.5%/mo, late-file 5%/mo, max 25% ceil, min $10).'
    ),
}


def _js_round_half_up(x: float) -> int:
    return int(Decimal(str(x)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def _id_interest_2026(tax_due: float, days: int) -> int:
    if tax_due <= 0 or days <= 0:
        return 0
    val = float(f'{tax_due * (0.06 / 365.0) * days:.2f}')
    return _js_round_half_up(val)


def _id_penalty(tax_due: float, mode: str, days: int) -> int:
    if tax_due <= 0 or days <= 0:
        return 0
    if mode == 'ind_late_pay':
        raw = 0.005 * tax_due * (days / 30.0)
    elif mode == 'ind_late_file':
        raw = 0.05 * tax_due * (days / 30.0)
    elif mode == 'sut_late_file':
        raw = 0.05 * tax_due * math.ceil(days / 30.0)
    else:
        raise ValueError(mode)
    # Match js/script.js Math.round, 25% cap (Math.ceil), $10 floor
    final = math.floor(raw + 0.5)
    if raw > tax_due * 0.25:
        final = math.ceil(tax_due * 0.25)
    if 0 < final < 10:
        final = 10
    return int(final)


def points():
    pts = []
    scenarios = [
        ('id_late_pay_90d', 'ind_late_pay', 90, 'Individual filed on time, paid 90d late (2026)'),
        ('id_late_pay_180d', 'ind_late_pay', 180, 'Individual filed on time, paid 180d late (2026)'),
        ('id_late_file_210d', 'ind_late_file', 210, 'Individual filed & paid 210d late, 25% cap (2026)'),
        ('id_sut_late_60d', 'sut_late_file', 60, 'SUT/Withholding filed 60d late (2026)'),
    ]
    amounts = [100, 500, 1_000, 5_000, 10_000, 50_000, 100_000]
    for fam, mode, days, desc in scenarios:
        for amt in amounts:
            pen = _id_penalty(amt, mode, days)
            intr = _id_interest_2026(amt, days)
            tot = float(pen + intr)
            case = {
                'kind': 'household',
                'household': {'usState': 'ID'},
                'extra': {
                    'tax_due': amt,
                    'days_late': days,
                    'mode': mode,
                    'penalty': pen,
                    'interest': intr,
                },
            }
            pts.append(F.pt(fam, case, amt, {'6000': tot}, note=f'{desc}: pen=${pen}, int=${intr}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='idaho_penalty_interest_2026.js')
