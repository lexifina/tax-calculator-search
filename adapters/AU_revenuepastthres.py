"""Australia (NSW): Revenue NSW 'Past rates and thresholds' for transfer duty and premium duty (page updated 26 June 2026).
URL: see META['url'] (registry row AU_revenuepastthres).
Fixed-point adapter (29 Nov 2026). Source saved once: raw/AU_revenuepastthres/source.txt.
Published schedules 'From 1 July 2025' and 'From 1 July 2024' (general rates; premium duty on residential land over the
premium threshold at 7.00 per 100). Prices are whole hundreds, so 'for every $100' needs no rounding rule. Points are dated
inside each period (the model picks the schedule by the case date). Older schedules (2019-2023) are not swept."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuepastthres'
META = {'id': ID, 'country': 'AU', 'tax': 'NSW transfer duty (past rates and thresholds)', 'tax_year': '1 July 2024 - 30 June 2026', 'model_year': 2025,
        'kind': 'table', 'case_kind': 'transfer', 'points': True, 'currency': 'AUD',
        'url': 'https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/transfer-duty/understanding-transfer-duty/calculate-transfer-duty/past-thresholds-and-rates',
        'headings': {'4400': 'transfer duty (general rates; premium duty on residential land)'},
        'families': [{'name': 'from_2025_07', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2025-09-15'}},
                     {'name': 'from_2024_07', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2024-09-15'}}]}
INPUTS = {'dutiable value': 'price', 'date of the agreement': 'date'}
# (lower bound, base duty, rate per 100 over the lower bound)
S2025 = [(0, 0, 1.25), (17_000, 212, 1.50), (37_000, 512, 1.75), (99_000, 1_597, 3.50), (372_000, 11_152, 4.50), (1_240_000, 50_212, 5.50), (3_721_000, 186_667, 7.00)]
S2024 = [(0, 0, 1.25), (17_000, 212, 1.50), (36_000, 497, 1.75), (97_000, 1_564, 3.50), (364_000, 10_909, 4.50), (1_212_000, 49_069, 5.50), (3_636_000, 182_389, 7.00)]
PRICES = [1_000, 10_000, 17_000, 25_000, 36_000, 37_000, 50_000, 97_000, 99_000, 200_000, 364_000, 372_000, 500_000, 850_000, 1_000_000,
          1_212_000, 1_240_000, 2_000_000, 3_636_000, 3_721_000, 5_000_000]


def duty(price, sched):
    lo, base, rate = [s for s in sched if price > s[0] or s[0] == 0][-1]
    d = base + (price - lo) / 100 * rate
    return max(d, 20.0)   # minimum duty $20 (from 1 February 2024)


def points():
    out = []
    for fam, date, sched in (('from_2025_07', '2025-09-15', S2025), ('from_2024_07', '2024-09-15', S2024)):
        for p in PRICES:
            out.append(F.pt(fam, {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': date, 'price': p}, p, {'4400': duty(p, sched)}, [s[0] for s in sched[1:]]))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
