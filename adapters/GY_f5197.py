"""Guyana: Guyana Revenue Authority (GRA) 'Importation of Motor Vehicles' rate tables (effective February 16, 2026).
URL: https://gra.gov.gy/business/customs-and-trade/imports/motor-vehicle/
Fixed-point adapter from the published 2026 GRA tables and worked examples.
Published rates effective February 16, 2026 (CIF in GYD):
  - Vehicles < 4 years old, Gasoline (Table 3):
      <=1000cc & 1001-1500cc: Duty 35% CIF, Excise 0%, VAT 0%
      1501-1800cc & 1801-2000cc: Duty 45% CIF, Excise 10% (CIF+Duty), VAT 14% (CIF+Duty+Excise)
      2001-3000cc: Duty 45% CIF, Excise 110% (CIF+Duty), VAT 14% (CIF+Duty+Excise)
      >3000cc: Duty 45% CIF, Excise 140% (CIF+Duty), VAT 14% (CIF+Duty+Excise)
  - Vehicles < 4 years old, Diesel & Semi-Diesel (Table 4):
      <=1500cc: Duty 35% CIF, Excise 0%, VAT 14% (CIF+Duty)
      1501-1800cc: Duty 45% CIF, Excise 10% (CIF+Duty), VAT 14% (CIF+Duty+Excise)
      2001-2500cc & >2500cc: Duty 45% CIF, Excise 110% (CIF+Duty), VAT 14% (CIF+Duty+Excise)
  - Vehicles >= 4 years old, <=1500cc, Gasoline (Table 1) & Diesel (Table 2):
      Duty 0%, Excise GYD 800,000 flat, VAT 0%
  - Electric vehicles (Table 5, <=100 kW and >100 kW): Duty 0%, Excise 0%, VAT 0%
  - extra_points(): Double cab pickups (Table A-22 Excise Tax Act Cap 82:03, eff. Feb 16, 2026: <=2000cc GYD 2,000,000;
    2001-2500cc GYD 3,000,000; VAT 0%) and >=4 yr >1500cc USD-formula cases (need FX rate input).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GY_f5197'
URL = 'https://gra.gov.gy/business/customs-and-trade/imports/motor-vehicle/'
META = {
    'id': ID, 'country': 'GY',
    'tax': 'motor vehicle import customs duty, excise tax and VAT (GRA, eff. 16 Feb 2026)',
    'tax_year': '2026 (effective 16 Feb 2026)', 'model_year': 2026,
    'kind': 'table', 'case_kind': 'vehicle', 'points': True, 'currency': 'GYD',
    'url': URL,
    'headings': {
        '5120': 'customs duty on imported motor vehicle, GYD',
        '5121': 'excise tax on imported motor vehicle, GYD',
        '5111': 'VAT on imported motor vehicle, GYD',
    },
    'families': [
        {'name': 'under_4yr_petrol', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2025}},
        {'name': 'under_4yr_diesel', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2025}},
        {'name': 'over_4yr_small', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'firstRegYear': 2020}},
        {'name': 'electric', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2025}},
    ],
    'extra_inputs': {
        'double_cab_pickup': 'double cab pickup body style (Table A-22 flat excise GYD 2M/3M)',
        'usd_gyd_fx': 'USD/GYD exchange rate for >=4 yr >1500cc USD-denominated excise formula',
    },
    'note': 'CIF values in GYD (e.g. 3,000,000 / 6,000,000 GYD); rates directly from GRA tables effective 16 Feb 2026.',
}
INPUTS = {'CIF value (GYD)': 'value', 'engine size (cc)': 'engineCcm', 'power (kW)': 'engineKw',
          'fuel': 'fuel', 'registration year': 'firstRegYear'}


def _calc_new(cif, duty_r, exc_r, vat_r):
    duty = cif * duty_r
    exc = (cif + duty) * exc_r
    vat = (cif + duty + exc) * vat_r
    return {'5120': round(duty, 2), '5121': round(exc, 2), '5111': round(vat, 2)}


def _veh(cif, fuel, reg, cc=0, kw=0, **kwextra):
    d = {'kind': 'vehicle', 'vehicleKind': 'car', 'value': cif, 'listPrice': cif, 'fuel': fuel, 'firstRegYear': reg}
    if cc:
        d['engineCcm'] = cc
    if kw:
        d['engineKw'] = kw
    d.update(kwextra)
    return d


def points():
    out = []
    # Table 3: Vehicles < 4 years old (Gasoline), CIF = GYD 3,000,000 (and GYD 6,000,000 on 2800cc matching worked-example proportions)
    petrol_bands = [
        (1000, 0.35, 0.00, 0.00),
        (1500, 0.35, 0.00, 0.00),
        (1501, 0.45, 0.10, 0.14),
        (1800, 0.45, 0.10, 0.14),
        (2000, 0.45, 0.10, 0.14),
        (2001, 0.45, 1.10, 0.14),
        (2800, 0.45, 1.10, 0.14),
        (3000, 0.45, 1.10, 0.14),
        (3001, 0.45, 1.40, 0.14),
        (3500, 0.45, 1.40, 0.14),
    ]
    for cc, dr, er, vr in petrol_bands:
        cif = 6_000_000 if cc == 2800 else 3_000_000
        out.append(F.pt('under_4yr_petrol', _veh(cif, 'petrol', 2025, cc=cc), cc,
                        _calc_new(cif, dr, er, vr), edges=[1000, 1500, 1800, 2000, 3000],
                        note=f'Table 3 <4yr petrol {cc}cc, CIF GYD {cif:,}'))
    # Table 4: Vehicles < 4 years old (Diesel & Semi-Diesel) — only bands explicitly printed
    diesel_bands = [
        (1500, 0.35, 0.00, 0.14),
        (1501, 0.45, 0.10, 0.14),
        (1800, 0.45, 0.10, 0.14),
        (2001, 0.45, 1.10, 0.14),
        (2500, 0.45, 1.10, 0.14),
        (2501, 0.45, 1.10, 0.14),
        (3000, 0.45, 1.10, 0.14),
    ]
    for cc, dr, er, vr in diesel_bands:
        cif = 3_000_000
        out.append(F.pt('under_4yr_diesel', _veh(cif, 'diesel', 2025, cc=cc), cc,
                        _calc_new(cif, dr, er, vr), edges=[1500, 1800, 2000, 2500],
                        note=f'Table 4 <4yr diesel {cc}cc, CIF GYD {cif:,}'))
    # Tables 1 & 2: Vehicles >= 4 years old, <=1500cc (flat GYD 800,000 excise, 0% duty, 0% VAT)
    for fuel, cc in (('petrol', 1000), ('petrol', 1500), ('diesel', 1500)):
        out.append(F.pt('over_4yr_small', _veh(2_000_000, fuel, 2020, cc=cc), cc,
                        {'5120': 0.0, '5121': 800_000.0, '5111': 0.0}, edges=[1000, 1500],
                        note=f'Table 1/2 >=4yr {fuel} {cc}cc, flat GYD 800,000 excise'))
    # Table 5: Electric vehicles (<=100 kW and >100 kW): 0% all taxes
    for kw in (80, 100, 150):
        out.append(F.pt('electric', _veh(4_000_000, 'electric', 2025, kw=kw), kw,
                        {'5120': 0.0, '5121': 0.0, '5111': 0.0}, edges=[100],
                        note=f'Table 5 electric {kw}kW: 0% duty/excise/VAT'))
    return F.number(out)


def extra_points():
    return [
        F.pt('double_cab_pickup', _veh(4_000_000, 'diesel', 2025, cc=2000, extra={'double_cab_pickup': True}),
             2000, {'5120': 0.0, '5121': 2_000_000.0, '5111': 0.0}, edges=[2000, 2500],
             note='Table A-22 double cab pickup <=2000cc: GYD 2,000,000 excise, 0% VAT'),
        F.pt('double_cab_pickup', _veh(4_000_000, 'diesel', 2025, cc=2500, extra={'double_cab_pickup': True}),
             2500, {'5120': 0.0, '5121': 3_000_000.0, '5111': 0.0}, edges=[2000, 2500],
             note='Table A-22 double cab pickup 2001-2500cc: GYD 3,000,000 excise, 0% VAT'),
        F.pt('over_4yr_usd_example', _veh(1_042_500, 'diesel', 2020, cc=1800, extra={'usd_gyd_fx': 208.5, 'cif_usd': 5000}),
             1800, {'5120': 0.0, '5121': round(21520 * 208.5, 2), '5111': 0.0},
             note='Page worked example: >=4yr diesel 1501-2000cc, CIF US$5,000 -> Excise US$21,520'),
    ]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
