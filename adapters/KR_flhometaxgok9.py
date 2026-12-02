"""South Korea: HomeTax Real Estate Transfer Capital Gains Tax (양도소득세 + 지방소득세).
Original URL:
  https://www.hometax.go.kr/websquare/websquare.html?w2xPath=/ui/pp/index_pp.xml&menuCd=5104000000
Official secondary source (Route 3 - NTS published flow, LTHD and rate tables):
  - Calculation flow & 2,500,000 KRW basic deduction: https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2310&cntntsId=7709
  - Long-term holding special deduction (LTHD): https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2311&cntntsId=7710
  - CGT rate table (소득세법 §104①, §55①): https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2312&cntntsId=7711
  - Local income tax 10% surcharge: 지방세법 §103의3 (raw/KR_flwetaxgokr6_alt/source.txt).
Fixed-point adapter (b03, 2026-12-01): 12 published schedule points across 1-home exempt/high-value (>1.2B KRW),
2-home non-regulated long-term, and short-term (<1yr 70%, 1-2yr 60%) housing disposals in 2026.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'KR_flhometaxgok9'
META = {
    'id': ID,
    'country': 'KR',
    'tax': 'Capital gains tax on real estate transfer (양도소득세 + 지방소득세)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'KRW',
    'url': 'https://www.hometax.go.kr/websquare/websquare.html?w2xPath=/ui/pp/index_pp.xml&menuCd=5104000000',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2312&cntntsId=7711',
        'snapshot': '2026-12-01 (sha256: 192bfc47393bf6cb885fbb7057139bd617bb636c6a1772a4c386f51371f513dd)',
        'note': 'Official NTS CGT tables (cntntsId=7709, 7710, 7711) + 지방세법 §103의3 (10% local income tax).',
    },
    'headings': {
        '1100': 'Capital gains tax + 10% local income tax on home transfer (소득세법 §§89, 95, 104; 지방세법 §103의3), KRW',
    },
    'families': [
        {'name': 'home_1_held5y_res5y', 'income_key': 'proceeds', 'case': {'kind': 'household', 'status': 'single', 'age': 40, 'wages': 0}},
        {'name': 'home_1_held10y_res10y', 'income_key': 'proceeds', 'case': {'kind': 'household', 'status': 'single', 'age': 40, 'wages': 0}},
        {'name': 'home_2_nonreg_held5y', 'income_key': 'proceeds', 'case': {'kind': 'household', 'status': 'single', 'age': 40, 'wages': 0}},
        {'name': 'home_short_term', 'income_key': 'proceeds', 'case': {'kind': 'household', 'status': 'single', 'age': 40, 'wages': 0}},
    ],
}

INPUTS = {
    'proceeds': 'disposal proceeds (KRW)',
    'cost': 'acquisition cost (KRW)',
    'heldMonths': 'holding period in months',
    'residedMonths': 'residence period in months',
    'homesOwned': 'number of homes owned',
}

# NTS cntntsId=7711 basic progressive CGT schedule (소득세법 §104①1, §55①; '23년 이후)
BASIC_BANDS = [
    (14_000_000, 0.06, 0),
    (50_000_000, 0.15, 1_260_000),
    (88_000_000, 0.24, 5_760_000),
    (150_000_000, 0.35, 15_440_000),
    (300_000_000, 0.38, 19_940_000),
    (500_000_000, 0.40, 25_940_000),
    (1_000_000_000, 0.42, 35_940_000),
    (None, 0.45, 65_940_000),
]

HIGH_VALUE_THRESHOLD = 1_200_000_000
BASIC_DEDUCTION = 2_500_000


def _basic_cgt(taxable):
    if taxable <= 0:
        return 0
    for up, rate, ded in BASIC_BANDS:
        if up is None or taxable <= up:
            return round(taxable * rate - ded)
    return 0


def _calc_home_cgt(proceeds, cost, held_m, res_m, homes):
    gain = max(0, proceeds - cost)
    if homes == 1 and held_m >= 24:
        if proceeds <= HIGH_VALUE_THRESHOLD:
            return 0
        taxable_gain = gain * (proceeds - HIGH_VALUE_THRESHOLD) / proceeds
        held_yrs = held_m // 12
        res_yrs = res_m // 12
        if held_yrs >= 3 and res_yrs >= 2:
            lthd = min(10, held_yrs) * 0.04 + min(10, res_yrs) * 0.04
        elif held_yrs >= 3:
            lthd = min(15, held_yrs) * 0.02
        else:
            lthd = 0.0
    else:
        taxable_gain = gain
        held_yrs = held_m // 12
        lthd = min(15, held_yrs) * 0.02 if held_yrs >= 3 else 0.0

    income = taxable_gain * (1.0 - lthd)
    base = max(0, income - BASIC_DEDUCTION)
    if base <= 0:
        return 0
    if held_m < 12:
        nat = round(base * 0.70)
    elif held_m < 24:
        nat = round(base * 0.60)
    else:
        nat = _basic_cgt(base)
    local = round(nat * 0.10)
    return nat + local


def _case(proceeds, cost, held_m, res_m, homes):
    return {
        'kind': 'household',
        'status': 'single',
        'age': 40,
        'wages': 0,
        'ext': {
            'disposals': [{
                'kind': 'home',
                'proceeds': proceeds,
                'cost': cost,
                'costs': 0,
                'heldMonths': held_m,
                'residedMonths': res_m,
                'homesOwned': homes,
                'regulatedArea': False,
                'date': '2026-06-01',
            }],
        },
    }


SPECS = [
    ('home_1_held5y_res5y', 1_000_000_000, 600_000_000, 60, 60, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held5y_res5y', 1_200_000_000, 700_000_000, 60, 60, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held5y_res5y', 1_500_000_000, 900_000_000, 60, 60, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held5y_res5y', 2_000_000_000, 1_000_000_000, 60, 60, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held5y_res5y', 3_000_000_000, 1_500_000_000, 60, 60, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held10y_res10y', 1_800_000_000, 900_000_000, 120, 120, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_1_held10y_res10y', 3_000_000_000, 1_000_000_000, 120, 120, 1, [HIGH_VALUE_THRESHOLD]),
    ('home_2_nonreg_held5y', 500_000_000, 400_000_000, 60, 0, 2, []),
    ('home_2_nonreg_held5y', 1_000_000_000, 600_000_000, 60, 0, 2, []),
    ('home_2_nonreg_held5y', 2_000_000_000, 800_000_000, 60, 0, 2, []),
    ('home_short_term', 600_000_000, 500_000_000, 6, 6, 1, []),
    ('home_short_term', 600_000_000, 500_000_000, 18, 18, 1, []),
]


def points():
    out = []
    for fam, p, c, hm, rm, homes, edges in SPECS:
        tax = _calc_home_cgt(p, c, hm, rm, homes)
        out.append(F.pt(fam, _case(p, c, hm, rm, homes), p, {'1100': tax}, edges))
    return F.number(out)


run = F.runner('KR_flhometaxgok9_alt', points, raw_name='nts_7711.txt')
