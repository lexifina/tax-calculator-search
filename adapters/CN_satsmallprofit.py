"""China: Ministry of Finance / State Taxation Administration Announcement 2023 No. 12 (财政部 税务总局公告2023年第12号, 关于进一步支持小微企业和个体工商户发展有关税费政策的公告),
as published by the STA Jiangsu Provincial Tax Service. In force 1 Jan 2023 to 31 Dec 2027, so it governs tax year 2026.
URL: https://jiangsu.chinatax.gov.cn/art/2023/8/2/art_8349_429588.html
Fixed-point adapter (op_manual, 30 Nov 2026). Source saved once: raw/CN_satsmallprofit/page.html, page.txt.
Opened while re-triaging the URL-less manual row CN_7430a (STA EIT prepayment interpretation; no comparable figures): China had no working check.
Printed rules used: art. 3, a small low-profit enterprise (小型微利企业) computes taxable income at 25 % and pays enterprise income tax at 20 %
(so 5 % of its annual taxable income); art. 5, it qualifies when annual taxable income is not over 3,000,000 yuan, staff not over 300 and
total assets not over 50,000,000 yuan (non-restricted industry). Points stop at 3,000,000: the page does not print the standard rate that
applies above it. The individual-business PIT halving (art. 1) and the six-taxes halving (art. 2) need inputs the company case lacks."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CN_satsmallprofit'
META = {'id': ID, 'country': 'CN', 'tax': 'Enterprise income tax, small low-profit enterprise relief (MOF/STA Announcement 2023 No. 12, 2023-2027)',
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'case_kind': 'company', 'points': True, 'currency': 'CNY',
        'url': 'https://jiangsu.chinatax.gov.cn/art/2023/8/2/art_8349_429588.html',
        'headings': {'1200': 'enterprise income tax of a qualifying small low-profit enterprise (25 % of taxable income at 20 %)'},
        'families': [{'name': 'small_low_profit', 'income_key': 'profit', 'case': {'kind': 'company', 'flags': {'employees': 50, 'assets': 10000000}}},
                     {'name': 'small_at_limits', 'income_key': 'profit', 'case': {'kind': 'company', 'flags': {'employees': 300, 'assets': 50000000}}}],
        'extra_inputs': {'individual_business': 'art. 1: individual industrial and commercial households pay half the PIT on business income up to 2,000,000 (needs the business-income PIT schedule, not printed here)'},
        'note': 'Taxable income = profit (no adjustments). Staff and assets are annual quarterly averages (the page); the case gives them as flags employees / assets.'}
INPUTS = {'年度应纳税所得额 (annual taxable income)': 'profit', '从业人数 (staff)': 'flags.employees', '资产总额 (total assets)': 'flags.assets'}
LIMIT = 3_000_000
PROFITS = [10_000, 100_000, 500_000, 1_000_000, 1_000_001, 1_500_000, 2_000_000, 2_500_000, 2_999_999, 3_000_000]


def _case(p, emp, assets):
    return {'kind': 'company', 'profit': p, 'turnover': p * 5, 'flags': {'employees': emp, 'assets': assets}}


def points():
    out = []
    for fam, emp, assets in (('small_low_profit', 50, 10_000_000), ('small_at_limits', 300, 50_000_000)):
        for p in PROFITS if fam == 'small_low_profit' else (500_000, 2_000_000, 3_000_000):
            out.append(F.pt(fam, _case(p, emp, assets), p, {'1200': p * 0.25 * 0.20}, [LIMIT]))
    return F.number(out)


run = F.runner(ID, points, raw_name='page.txt')


def snap(x):
    return int(round(x))
