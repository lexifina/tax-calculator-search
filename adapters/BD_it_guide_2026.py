"""Bangladesh: Individual Income Tax Guide (AY 2026-27) — Route 3 official NBR/statutory tables.

Replaces the NBR Income Tax Guide PDF
`https://nbr.gov.bd/uploads/news-scroller/Aykor_Nirdashikha_2026-2027_BG_Press_Modify_Copy.pdf`
with the exact same AY 2026-27 rules from the official NBR Income Tax Circular 2026-27
(official page, copy of 2026-09-24, cached in `raw/BD_it_circular_2026/Aykor_Poripothro_2026-2027.pdf`)
and Finance Act 2026 / Income Tax Act 2023 consolidation (held in
`global/xbtest/raw/xr1/sources/bd_schedule2026_410.txt.gz`).

Covers AY 2026-27 provisions complementary to `BD_it_circular_2026`:
  - Special exempt limits (FA 2026 Sched 2 Part 1): female 4,50,000; disabled 5,25,000;
    gazetted war-wounded freedom fighter / July warrior 5,50,000 BDT.
  - Minimum tax: 5,000 BDT (1,000 BDT for new taxpayers) when total income > exempt limit.
  - Section 78 investment rebate (FA 2026 s. 61): least of 3% of regular taxable income,
    10% of eligible investment, 7,50,000 BDT.
  - Natural-person dividend tax (Seventh Sched para 2(a), FA 2026 s. 158(b)): 15% separate rate.
  - Net wealth surcharge (Sched 2 Part 2): 10% (>4cr), 20% (>10cr), 30% (>20cr), 35% (>50cr)
    on tax before rebate.
"""
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BD_it_guide_2026'

_ORIG_URL = 'https://nbr.gov.bd/uploads/news-scroller/Aykor_Nirdashikha_2026-2027_BG_Press_Modify_Copy.pdf'
_ARCHIVE_CIRCULAR_URL = (
    ''
    'https://nbr.gov.bd/uploads/news-scroller/Aykor_Poripothro_2026-2027_BG_Press_Modify_Copy.pdf'
)

META = {
    'id': ID,
    'country': 'BD',
    'model_year': 2026,
    'tax_year': '2026-27',
    'tax': 'Individual income tax guide (AY 2026-27): thresholds, s.78 rebate, dividends, wealth surcharge',
    'currency': 'BDT',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'female_disabled_warrior'},
        {'name': 'investment_rebate_s78'},
        {'name': 'dividend_15pct'},
        {'name': 'net_wealth_surcharge'},
    ],
    'headings': {
        '1100:incomeTax': 'Bangladesh individual income tax (AY 2026-27)',
        '1100:netWealthSurcharge': 'Bangladesh net wealth surcharge (AY 2026-27)',
    },
    'source_url': _ARCHIVE_CIRCULAR_URL,
    'secondary_source': {
        'route': 3,
        'url': _ARCHIVE_CIRCULAR_URL,
        'snapshot': '2026-09-24',
        'note': (
            'NBR Income Tax Guide 2026-27 PDF on official page, copy of 2026-09-24 truncates at 5 MB; '
            'uses exact same AY 2026-27 rules from NBR Income Tax Circular 2026-27 '
            '(official page, copy of 2026-09-24) and Finance Act 2026 / ITA 2023 statutory text.'
        ),
    },
}


def _round_half_up(x: Fraction) -> int:
    # ITA 2023 s. 331: 50 paisa or more rounds up to 1 Taka
    return int((x * 2 + 1) // 2) if x >= 0 else -int((-x * 2 + 1) // 2)


def _slab_tax(ti: Fraction, exempt: int) -> Fraction:
    bands = [
        (Fraction(exempt), Fraction(0)),
        (Fraction(300_000), Fraction(10, 100)),
        (Fraction(400_000), Fraction(15, 100)),
        (Fraction(500_000), Fraction(20, 100)),
        (Fraction(2_000_000), Fraction(25, 100)),
    ]
    rem = max(Fraction(0), ti)
    tax = Fraction(0)
    for width, rate in bands:
        chunk = min(rem, width)
        tax += chunk * rate
        rem -= chunk
        if rem <= 0:
            break
    if rem > 0:
        tax += rem * Fraction(30, 100)
    return tax


def _calc_bd(
    wages: int = 0,
    age: int = 35,
    female: bool = False,
    disabled: bool = False,
    warrior: bool = False,
    new_taxpayer: bool = False,
    investment: int = 0,
    dividends: int = 0,
    net_wealth: int = 0,
) -> tuple[int, int]:
    if warrior:
        exempt = 550_000
    elif disabled:
        exempt = 525_000
    elif female or age >= 65:
        exempt = 450_000
    else:
        exempt = 400_000

    sal_exempt = min(Fraction(wages, 3), Fraction(500_000))
    regular_ti = max(Fraction(0), Fraction(wages) - sal_exempt)
    div_ti = Fraction(max(0, dividends))
    total_ti = regular_ti + div_ti

    tax_before_rebate = _slab_tax(regular_ti, exempt) + div_ti * Fraction(15, 100)
    rebate_cap = min(
        regular_ti * Fraction(3, 100),
        Fraction(max(0, investment)) * Fraction(10, 100),
        Fraction(750_000),
    )
    rebate = min(tax_before_rebate, rebate_cap)
    after_rebate = tax_before_rebate - rebate

    if total_ti > exempt:
        min_tax = Fraction(1_000 if new_taxpayer else 5_000)
        due = max(after_rebate, min_tax)
    else:
        due = after_rebate

    if net_wealth > 500_000_000:
        sur_rate = Fraction(35, 100)
    elif net_wealth > 200_000_000:
        sur_rate = Fraction(30, 100)
    elif net_wealth > 100_000_000:
        sur_rate = Fraction(20, 100)
    elif net_wealth > 40_000_000:
        sur_rate = Fraction(10, 100)
    else:
        sur_rate = Fraction(0)

    surcharge = tax_before_rebate * sur_rate
    return _round_half_up(due), _round_half_up(surcharge)


def points():
    pts = []

    # 1. Special exempt limits: female (450k), disabled (525k), warrior (550k)
    for w in (600_000, 750_000, 1_500_000):
        it, _ = _calc_bd(wages=w, female=True)
        pts.append(F.pt(
            'female_disabled_warrior',
            {'wages': w, 'age': 35, 'household': {'bdSex1': 'female'}},
            w,
            {'1100:incomeTax': it},
            note=f'female exempt=450k, wages={w}',
        ))
    for w in (750_000, 900_000, 1_500_000):
        it, _ = _calc_bd(wages=w, disabled=True)
        pts.append(F.pt(
            'female_disabled_warrior',
            {'wages': w, 'age': 35, 'household': {'bdDisabled1': True}},
            w,
            {'1100:incomeTax': it},
            note=f'disabled exempt=525k, wages={w}',
        ))
    for w in (800_000, 900_000, 1_500_000):
        it, _ = _calc_bd(wages=w, warrior=True)
        pts.append(F.pt(
            'female_disabled_warrior',
            {'wages': w, 'age': 35, 'household': {'bdWarrior1': True}},
            w,
            {'1100:incomeTax': it},
            note=f'warrior exempt=550k, wages={w}',
        ))

    # 2. Section 78 investment rebate (FA 2026 s. 61: 10% of inv, 3% of regular TI, max 7.5 lakh) + min tax
    rebate_cases = [
        (750_000, 200_000, False),     # regular TI 500k -> tax 10k, rebate 15k -> capped to min tax 5k
        (750_000, 200_000, True),      # new taxpayer -> min tax 1k
        (1_500_000, 200_000, False),   # regular TI 1000k -> tax 75k, rebate min(30k, 20k)=20k -> 55k
        (3_000_000, 500_000, False),   # regular TI 2500k -> rebate min(75k, 50k)=50k
        (3_000_000, 2_000_000, False), # regular TI 2500k -> rebate min(75k, 200k)=75k (3% binds)
        (40_000_000, 10_000_000, False), # regular TI 39.5M -> cap 750k binds
    ]
    for w, inv, new_tp in rebate_cases:
        it, _ = _calc_bd(wages=w, investment=inv, new_taxpayer=new_tp)
        extra = {'pensionContributions': inv}
        if new_tp:
            extra['bdNewTaxpayer'] = True
        pts.append(F.pt(
            'investment_rebate_s78',
            {'wages': w, 'age': 40, 'household': extra},
            w,
            {'1100:incomeTax': it},
            note=f'wages={w}, inv={inv}, newTaxpayer={new_tp}',
        ))

    # 3. Natural-person dividends (15% separate rate under Seventh Sched para 2(a) / FA 2026 s. 158(b))
    div_cases = [
        (300_000, 200_000),   # regular TI 200k + div 200k = 400k <= 400k exempt -> 15% of 200k = 30k (no min tax since total <= 400k)
        (600_000, 200_000),   # regular TI 400k + div 200k = 600k > 400k -> div tax 30k
        (1_500_000, 200_000), # regular TI 1000k (tax 75k) + div 200k (30k) = 105k
        (1_500_000, 500_000),
    ]
    for w, div in div_cases:
        it, _ = _calc_bd(wages=w, dividends=div)
        pts.append(F.pt(
            'dividend_15pct',
            {'wages': w, 'age': 35, 'household': {'dividends': div}},
            w + div,
            {'1100:incomeTax': it},
            note=f'wages={w}, dividends={div}',
        ))

    # 4. Net wealth surcharge (Sched 2 Part 2: <=4cr 0%, >4cr 10%, >10cr 20%, >20cr 30%, >50cr 35%)
    for nw in (40_000_000, 50_000_000, 150_000_000, 250_000_000, 600_000_000):
        it, sur = _calc_bd(wages=3_000_000, net_wealth=nw)
        pts.append(F.pt(
            'net_wealth_surcharge',
            {'wages': 3_000_000, 'age': 40, 'household': {'bdNetWealth': nw}},
            3_000_000,
            {'1100:incomeTax': it, '1100:netWealthSurcharge': sur},
            note=f'wages=3M, netWealth={nw}',
        ))

    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
