"""Japan NTA Reiwa 8 (2026) Salary Withholding Computer Formula (月額表の甲欄を適用する給与等に対する源泉徴収税額の電算機計算の特例).

Official source: https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/data/18.pdf
(平成24年3月31日財務省告示第116号, 令和7年4月30日財務省告示第123号改正, 令和8年分).
Fixed-point adapter. Source saved once: raw/JP_b0be4/source.txt (from 18.pdf).
Computes monthly withholding income tax + 2.1% reconstruction surtax via Schedules 1-4 (別表第一〜第四) on
post-SI monthly salary A, annualized x12, across 3 families (kou_0dep_single, kou_1dep_married, kou_2dep_married_1c).
"""
import os, sys, math
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'JP_b0be4'
URL = 'https://www.nta.go.jp/publication/pamph/gensen/zeigakuhyo2026/data/18.pdf'
META = {
    'id': ID,
    'country': 'JP',
    'tax': 'Payroll withholding tax — NTA Reiwa 8 (2026) Computer Formula (電算機計算の特例 別表第一〜第四)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'JPY',
    'url': URL,
    'headings': {
        '1100': 'Annualized national withholding income tax incl. 2.1% reconstruction surtax (12 x monthly formula JPY)',
    },
    'families': [
        {'name': 'kou_0dep_single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'kou_1dep_married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': []}},
        {'name': 'kou_2dep_married_1c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [17]}},
    ],
    'note': (
        'Official NTA Reiwa 8 (2026) computer withholding formula (18.pdf, 別表第一〜第四). '
        'Input A is monthly salary after social insurance deduction, annualized x12 as wages (same convention as JP_flntagojp1). '
        'Excludes municipal/prefectural inhabitant tax (住民税).'
    ),
}
INPUTS = {
    'monthly_post_si_salary_jpy (A)': 'wages / 12',
    'spouse_deduction': 'married & spouse.wages == 0',
    'dependent_count (age >= 16)': 'children',
}

# Sample monthly A values covering all Schedule 1 brackets, Schedule 3 basic-deduction taper, and Schedule 4 brackets
SAMPLE_A = [
    105_000, 158_333, 158_334, 250_000, 300_000, 450_000,
    550_000, 708_330, 708_331, 1_000_000, 1_800_000,
    2_120_833, 2_120_834, 2_162_500, 2_204_167, 2_245_834, 3_600_000,
]
EDGES_W = [x * 12 for x in (158_333, 300_000, 550_000, 708_331, 2_120_834, 2_162_500, 2_204_167, 2_245_834)]


def _ceil_yen(d):
    return int(d.to_integral_value(rounding=ROUND_CEILING))


def _formula_month(A, dep_count):
    dA = Decimal(A)
    # 別表第一: 給与所得控除の額 (1円未満切り上げ)
    if A <= 158_333:
        ded1 = 54_167
    elif A <= 299_999:
        ded1 = _ceil_yen(dA * Decimal('0.30') + Decimal('6667'))
    elif A <= 549_999:
        ded1 = _ceil_yen(dA * Decimal('0.20') + Decimal('36667'))
    elif A <= 708_330:
        ded1 = _ceil_yen(dA * Decimal('0.10') + Decimal('91667'))
    else:
        ded1 = 162_500

    # 別表第二: 配偶者控除・扶養控除
    ded2 = 31_667 * dep_count

    # 別表第三: 基礎控除の額
    if A <= 2_120_833:
        ded3 = 48_334
    elif A <= 2_162_499:
        ded3 = 40_000
    elif A <= 2_204_166:
        ded3 = 26_667
    elif A <= 2_245_833:
        ded3 = 13_334
    else:
        ded3 = 0

    B = max(0, A - ded1 - ded2 - ded3)
    dB = Decimal(B)

    # 別表第四: 税額の算式
    if B <= 162_500:
        raw = dB * Decimal('0.05105')
    elif B <= 275_000:
        raw = dB * Decimal('0.10210') - Decimal('8296')
    elif B <= 579_166:
        raw = dB * Decimal('0.20420') - Decimal('36374')
    elif B <= 750_000:
        raw = dB * Decimal('0.23483') - Decimal('54113')
    elif B <= 1_500_000:
        raw = dB * Decimal('0.33693') - Decimal('130688')
    elif B <= 3_333_333:
        raw = dB * Decimal('0.40840') - Decimal('237893')
    else:
        raw = dB * Decimal('0.45945') - Decimal('408061')

    # 10円未満四捨五入
    return int((raw / Decimal('10')).to_integral_value(rounding=ROUND_HALF_UP)) * 10


def points():
    out = []
    for fam in META['families']:
        c = fam['case']
        dep = (1 if (c.get('married') and (c.get('spouse') or {}).get('wages', 0) == 0) else 0) + sum(1 for ch in c.get('children', []) if ch >= 16)
        for A in SAMPLE_A:
            # A is post-SI salary; pass jpMonthlyPay=A+1, jpMonthlySocialInsurance=1 (>0) so model does not deduct statutory SI a second time
            case = dict(
                c,
                wages=(A + 1) * 12,
                household={
                    'withholdingPeriod': 'year',
                    'jpMonthlyPay': A + 1,
                    'jpMonthlySocialInsurance': 1,
                    'withholdingDependents': dep,
                },
            )
            ann_tax = _formula_month(A, dep) * 12
            out.append(F.pt(fam['name'], case, A * 12, {'1100': ann_tax}, EDGES_W))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
