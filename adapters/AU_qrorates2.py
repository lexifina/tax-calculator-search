"""Australia (Queensland): Mineral royalty rates (QRO / Mineral Resources (Royalty) Regulation 2025).

Official QRO page: https://qro.qld.gov.au/royalty/calculate-mineral/rates/
Official regulation: Mineral Resources (Royalty) Regulation 2025 (SL 2025 No. 108), Schedule 1.
Saved source: raw/AU_qrorates2/source.txt.
Heading 6000: other taxes (mineral royalties, AUD).
"""
from decimal import Decimal, ROUND_DOWN
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_qrorates2'
URL = 'https://qro.qld.gov.au/royalty/calculate-mineral/rates/'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland Mineral Royalty (QRO)',
    'tax_year': '2025-26',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {'6000': 'Queensland Mineral Royalty (AUD)'},
    'families': [
        {
            'name': 'qld_mineral_royalty',
            'income_key': 'company.profit',
            'case': {'kind': 'company', 'company': {'region': 'QLD'}},
        },
    ],
    'extra_inputs': {
        'mineral': 'mineral name / category',
        'quantity': 'quantity sold, disposed of or used (tonnes, kg, or oz)',
        'avg_price': 'average price per unit (AUD)',
    },
}


def _round_down_dp(val: Decimal, dp: str) -> Decimal:
    return val.quantize(Decimal(dp), rounding=ROUND_DOWN)


def _round_down_step(val: Decimal, step: Decimal) -> Decimal:
    return (val / step).to_integral_value(rounding=ROUND_DOWN) * step


def coal_rate_pct(ap: Decimal) -> Decimal:
    if ap <= Decimal('100'):
        return Decimal('7.00')
    rr = Decimal('7') + ((ap - Decimal('100')) / ap) * Decimal('5.5')
    if ap > Decimal('150'):
        rr += ((ap - Decimal('150')) / ap) * Decimal('2.5')
    if ap > Decimal('175'):
        rr += ((ap - Decimal('175')) / ap) * Decimal('5')
    if ap > Decimal('225'):
        rr += ((ap - Decimal('225')) / ap) * Decimal('10')
    if ap > Decimal('300'):
        rr += ((ap - Decimal('300')) / ap) * Decimal('10')
    return _round_down_dp(rr, '0.01')


def prescribed_rate_pct(amp: Decimal, rp1: Decimal, rp2: Decimal) -> Decimal:
    if amp <= rp1:
        return Decimal('2.50')
    if amp >= rp2:
        return Decimal('5.00')
    pp = Decimal('2.5') + ((amp - rp1) / (rp2 - rp1)) * Decimal('2.5')
    return _round_down_step(pp, Decimal('0.02'))


def iron_ore_royalty(tonnes: Decimal, ap: Decimal) -> Decimal:
    if ap <= Decimal('100'):
        return (tonnes * Decimal('1.25')).quantize(Decimal('0.01'))
    p = Decimal('1.25') + ((ap - Decimal('100')) / ap) * Decimal('1.25')
    rate_pct = max(Decimal('1.25'), _round_down_step(p, Decimal('0.02')))
    return (tonnes * ap * rate_pct / Decimal('100')).quantize(Decimal('0.01'))


def uranium_royalty(kg: Decimal, ap: Decimal) -> Decimal:
    if ap <= Decimal('220'):
        rate_pct = Decimal('5.00')
    else:
        rr = Decimal('5') + ((ap - Decimal('220')) / ap) * Decimal('5')
        rate_pct = _round_down_dp(rr, '0.01')
    return (kg * ap * rate_pct / Decimal('100')).quantize(Decimal('0.01'))


def points():
    pts = []
    # Coal (Sch 1, s.5): 10,000 tonnes at representative prices across all 6 tiers
    for ap_str in ['80', '120', '160', '200', '250', '350']:
        ap = Decimal(ap_str)
        tonnes = Decimal('10000')
        rr = coal_rate_pct(ap)
        tax = (tonnes * ap * rr / Decimal('100')).quantize(Decimal('0.01'))
        pts.append(F.pt(
            'qld_coal_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': 'coal',
             'tonnes': 10000, 'avg_price_per_tonne': int(ap_str)}},
            int(ap * tonnes),
            {'6000': float(tax)},
            [],
            note=f'Coal AP=${ap_str}/t -> rate {rr}%',
        ))

    # Prescribed minerals (Sch 1, s.1-2): Copper ($3,600-$9,200) & Gold ($600-$890/oz)
    for name, rp1, rp2, amp, qty, unit in [
        ('copper', '3600', '9200', '3000', 1000, 't'),
        ('copper', '3600', '9200', '8300', 1000, 't'),
        ('copper', '3600', '9200', '10000', 1000, 't'),
        ('gold', '600', '890', '550', 1000, 'oz'),
        ('gold', '600', '890', '745', 1000, 'oz'),
        ('gold', '600', '890', '4000', 1000, 'oz'),
    ]:
        rr = prescribed_rate_pct(Decimal(amp), Decimal(rp1), Decimal(rp2))
        val = Decimal(qty) * Decimal(amp)
        tax = (val * rr / Decimal('100')).quantize(Decimal('0.01'))
        pts.append(F.pt(
            'qld_prescribed_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': name,
             'quantity': qty, 'unit': unit, 'avg_market_price': int(amp)}},
            int(val),
            {'6000': float(tax)},
            [],
            note=f'{name} AMP=${amp}/{unit} -> rate {rr}%',
        ))

    # Iron ore (Sch 1, s.12) & Uranium (Sch 1, s.13)
    for ap_str in ['80', '150']:
        ap = Decimal(ap_str)
        tonnes = Decimal('10000')
        tax = iron_ore_royalty(tonnes, ap)
        pts.append(F.pt(
            'qld_iron_ore_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': 'iron_ore',
             'tonnes': 10000, 'avg_price_per_tonne': int(ap_str)}},
            int(tonnes * ap),
            {'6000': float(tax)},
            [],
            note=f'Iron ore AP=${ap_str}/t',
        ))
    for ap_str in ['200', '300']:
        ap = Decimal(ap_str)
        kg = Decimal('10000')
        tax = uranium_royalty(kg, ap)
        pts.append(F.pt(
            'qld_uranium_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': 'uranium',
             'kg': 10000, 'avg_price_per_kg': int(ap_str)}},
            int(kg * ap),
            {'6000': float(tax)},
            [],
            note=f'Uranium AP=${ap_str}/kg',
        ))

    # Bauxite (Sch 1, s.4): outside QLD ($15/t -> $2/t floor, $50/t -> 10%), inside QLD ($1.50/t)
    for dest, ap_str, tax_val, note in [
        ('outside_qld', '15', 20000.0, 'Bauxite outside QLD AP=$15/t -> $2.00/t floor'),
        ('outside_qld', '50', 50000.0, 'Bauxite outside QLD AP=$50/t -> 10% ($5.00/t)'),
        ('inside_qld', '30', 15000.0, 'Bauxite inside QLD only -> $1.50/t'),
    ]:
        pts.append(F.pt(
            'qld_bauxite_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': 'bauxite',
             'tonnes': 10000, 'avg_price_per_tonne': int(ap_str), 'consumption': dest}},
            10000 * int(ap_str),
            {'6000': tax_val},
            [],
            note=note,
        ))

    # Flat-rate particular minerals (Sch 1, s.3) for 10,000 tonnes
    for name, rate in [
        ('bentonite', 1.80),
        ('salt', 1.50),
        ('silica', 0.90),
        ('marble', 1.00),
        ('limestone', 0.75),
        ('sand_gravel', 0.50),
    ]:
        pts.append(F.pt(
            'qld_particular_mineral_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': name, 'tonnes': 10000}},
            10000,
            {'6000': round(10000 * rate, 2)},
            [],
            note=f'{name} flat ${rate:.2f}/t',
        ))

    # Fixed ad-valorem minerals (Sch 1, s.6, s.8, s.9, s.14) on $1,000,000 value
    for name, pct in [
        ('mineral_sands', 0.05),
        ('rare_earths', 0.027),
        ('gemstones', 0.025),
        ('unlisted_mineral', 0.025),
    ]:
        pts.append(F.pt(
            'qld_advalorem_royalty',
            {'kind': 'company', 'company': {'region': 'QLD', 'mineral': name, 'value': 1000000}},
            1000000,
            {'6000': round(1000000 * pct, 2)},
            [],
            note=f'{name} flat {pct*100:.1f}%',
        ))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return F.snap_points(META, points(), [])
