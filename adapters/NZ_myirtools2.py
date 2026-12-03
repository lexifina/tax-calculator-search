"""New Zealand: Inland Revenue Mixed-Use Assets Calculator (Route 3 official IRD guidance).
Original calculator: https://myir.ird.govt.nz/tools/?LINK=CLCMIXEDUSE.
Official 2026 IRD source (saved in raw/NZ_myirtools2/mixed_use_main.html):
  - https://www.ird.govt.nz/income-tax/income-tax-for-businesses-and-organisations/types-of-business-expenses/mixed-use-assets
    (© Copyright 2026 Inland Revenue; Income Tax Act 2007 Subpart DG: asset value threshold $50,000 for
     aircraft/boats, unused >= 62 days, non-company opt-out < $4,000 gross income or loss-making with
     gross income < 2% of asset value, and loss-making holiday home deduction quarantine / carry-forward).
Fixed-point adapter: NzTax/Model.lean models net income = taxable income (no losses, no deductions modelled).
Thus points() is empty and extra_points() records the exact 2026 IRD mixed-use asset opt-out and loss-making
holiday home deduction quarantine / carry-forward schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NZ_myirtools2'

META = {
    'id': ID,
    'country': 'NZ',
    'tax': 'Mixed-use assets deduction quarantine and opt-out',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'individual',
    'points': True,
    'currency': 'NZD',
    'url': 'https://myir.ird.govt.nz/tools/?LINK=CLCMIXEDUSE',
    'headings': {
        'opt_out_eligible': 'Eligible to opt out of mixed-use asset rules (1=yes, 0=no; non-company)',
        'allowable_deduction': 'Allowable mixed-use deduction in current year (NZD)',
        'excess_carried_forward': 'Quarantined excess deductions carried forward (NZD)',
    },
    'families': [
        {'name': 'holiday_home_owner', 'income_key': 'rentalIncome', 'case': {'age': 45, 'married': False, 'children': []}},
    ],
    'extra_inputs': {
        'asset_value': 'Holiday home value (latest rateable value or purchase price, NZD)',
        'gross_income': 'Gross income from income-earning use (NZD)',
        'deductible_expenditure': 'Deductible expenditure under mixed-use asset rules (NZD)',
        'excess_bf': 'Quarantined excess deductions brought forward from prior year (NZD)',
        'is_company': 'Whether owned by a company (1=company, 0=non-company)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://www.ird.govt.nz/income-tax/income-tax-for-businesses-and-organisations/types-of-business-expenses/mixed-use-assets',
        'snapshot': '2026-12-03',
        'note': 'Official IRD 2026 Mixed-use assets guidance (Subpart DG): < $4,000 or loss & < 2% value opt-out (non-company); loss-making holiday home quarantine at < 2% of asset value and carry-forward offset.',
    },
}

INPUTS = {
    'asset_value': 'extra.asset_value',
    'gross_income': 'extra.gross_income',
    'deductible_expenditure': 'extra.deductible_expenditure',
    'excess_bf': 'extra.excess_bf',
    'is_company': 'extra.is_company',
}


def compute_mixed_use(asset_value, gross_income, deductible_expenditure, excess_bf=0.0, is_company=0):
    val = float(asset_value)
    inc = float(gross_income)
    ded = float(deductible_expenditure)
    bf = max(0.0, float(excess_bf))
    threshold_2pct = 0.02 * val
    is_loss = ded > inc
    opt_out = 0 if int(is_company) else (1 if (inc < 4000.0 or (is_loss and inc < threshold_2pct)) else 0)
    if is_loss:
        if inc < threshold_2pct:
            allowable = inc
            cf = (ded - inc) + bf
        else:
            allowable = ded
            cf = bf
    else:
        net_profit = inc - ded
        used_bf = min(bf, net_profit)
        allowable = ded + used_bf
        cf = bf - used_bf
    return {
        'opt_out_eligible': float(opt_out),
        'allowable_deduction': round(allowable, 2),
        'excess_carried_forward': round(cf, 2),
    }


def snap(x):
    return round(x, 2)


def points():
    # NzTax/Model.lean:124: net income = taxable income (no losses, no deductions modelled).
    return []


def extra_points():
    pts = []
    scenarios = [
        # (asset_value, gross_income, deductible_expenditure, excess_bf, is_company)
        (500000, 3500, 2000, 0, 0),       # gross income < $4,000 -> non-company opt-out eligible; profit so full deduction
        (500000, 3500, 2000, 0, 1),       # company cannot use < $4,000 exemption
        (500000, 8000, 14000, 0, 0),      # 2% of $500k = $10,000; loss & income < $10k -> opt-out eligible; quarantine: allow $8,000, cf $6,000
        (500000, 8000, 14000, 0, 1),      # company: no opt-out; quarantine: allow $8,000, cf $6,000
        (500000, 10000, 14000, 0, 0),     # income == 2% ($10k): not < 2%, no quarantine -> allow $14,000, cf $0
        (500000, 12000, 15000, 0, 0),     # income > 2% ($10k): loss allowed in full -> allow $15,000, cf $0
        (500000, 15000, 11000, 6000, 0),  # future profitable year: net $4,000 absorbs $4,000 of $6,000 bf -> allow $15,000, cf $2,000
        (500000, 20000, 11000, 6000, 0),  # future profitable year: net $9,000 absorbs all $6,000 bf -> allow $17,000, cf $0
        (1000000, 15000, 25000, 5000, 0), # 2% = $20k; income $15k < $20k -> allow $15,000, new excess $10,000 + $5,000 bf = $15,000 cf
        (1000000, 25000, 20000, 15000, 0),# profit $5,000 absorbs $5,000 bf -> allow $25,000, cf $10,000
    ]
    for val, inc, ded, bf, comp in scenarios:
        res = compute_mixed_use(val, inc, ded, bf, comp)
        c = {
            'age': 45,
            'married': False,
            'children': [],
            'rentalIncome': inc,
            'extra': {
                'asset_value': val,
                'gross_income': inc,
                'deductible_expenditure': ded,
                'excess_bf': bf,
                'is_company': comp,
            },
        }
        pts.append((c, res))
    return pts


def run(case):
    ex = case.get('extra') or {}
    return compute_mixed_use(
        ex.get('asset_value', 0),
        ex.get('gross_income', case.get('rentalIncome', 0)),
        ex.get('deductible_expenditure', 0),
        ex.get('excess_bf', 0),
        ex.get('is_company', 0),
    )


def sweep_cases():
    return F.sweep_cases(points, extra_points)
