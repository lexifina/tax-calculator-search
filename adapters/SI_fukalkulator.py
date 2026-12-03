"""Slovenia FURS CBAM Calculator (Excel .xlsx, 2026 definitive period).

Official workbook: raw/SI_fukalkulator/source.xlsx ('Kalkulator Dejanski', 'Parametri', 'RVb')
Verified 2026 formulas from workbook XML:
- Parametri!A5:C5: Leto=2026, MSKF=1, CBAM_free_alloc=0.975
- V8 = IF(B8="2710 00 00", 0, IF(OR(EU, AnnexIII), "Izvzeta država", (ROUND(SEE,5) - RVb * 1 * 0.975) * ROUND(mass,5)))
- V3 = ROUND(SUM(V8:V1000001), 0)  [whole CBAM certificates, 1 cert = 1 tCO2e]
- V4 = V3 * V2                     [total EUR at ETS certificate price V2]
Benchmarks RVb taken verbatim from RVb sheet:
- 2523 10 00 grey clinker (A): 0.666 tCO2e/t
- 2523 21 00 white portland cement: 0.859 tCO2e/t
- 2804 10 00 hydrogen: 5.089 tCO2e/t
- 2814 10 00 anhydrous ammonia: 1.522 tCO2e/t
- 7208 90 20 hot-rolled flat steel (C): 1.370 tCO2e/t
- 7601 10 10 unwrought unalloyed aluminium (K): 1.423 tCO2e/t
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SI_fukalkulator'
URL = 'https://www.fu.gov.si/fileadmin/Internet/Drugo/Posebna_podrocja/CBAM/Opis/KalkulatorCBAM.xlsx'

META = {
    'id': ID,
    'country': 'SI',
    'url': URL,
    'tax': 'CBAM Carbon Border Adjustment Mechanism (Regulation (EU) 2023/956, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'excel',
    'points': True,
    'currency': 'EUR',
    'case_kind': 'company',
    'headings': ['5121'],
    'families': [],
    'jurisdiction': 'SI',
    'note': 'Fixed points evaluated from official FURS Kalkulator_CBAM.xlsx (Kalkulator Dejanski, Parametri 2026: MSKF=1, free-alloc=0.975, RVb sheet). Outputs total CBAM certificate cost in EUR.',
}

_EXEMPT_ORIGINS = {'DE', 'AT', 'IT', 'HR', 'IS', 'LI', 'NO', 'CH'}


def _xlsx_cbam(cn_code, origin, mass_tonnes, see_tco2e_per_t, rvb, ets_price):
    if cn_code == '2710 00 00' or origin in _EXEMPT_ORIGINS or see_tco2e_per_t == 0:
        return 0.0
    mskf = 1.0
    free_alloc = 0.975
    v8 = (round(see_tco2e_per_t, 5) - rvb * mskf * free_alloc) * round(mass_tonnes, 5)
    certs = round(v8)
    return float(max(0, certs) * ets_price)


_SPECS = [
    # Non-EU commercial imports across CBAM sectors (RVb benchmarks verbatim from RVb sheet)
    ('cement_clinker_tr_4000t',   dict(cn_code='2523 10 00', origin='TR', mass_tonnes=4000.0, see_tco2e_per_t=0.666, rvb=0.666, ets_price=70.0)),
    ('cement_clinker_eg_high',    dict(cn_code='2523 10 00', origin='EG', mass_tonnes=1000.0, see_tco2e_per_t=0.850, rvb=0.666, ets_price=75.0)),
    ('cement_white_cn_2000t',     dict(cn_code='2523 21 00', origin='CN', mass_tonnes=2000.0, see_tco2e_per_t=0.950, rvb=0.859, ets_price=80.0)),
    ('steel_hr_in_1000t',         dict(cn_code='7208 90 20', origin='IN', mass_tonnes=1000.0, see_tco2e_per_t=1.800, rvb=1.370, ets_price=70.0)),
    ('steel_hr_cn_3000t',         dict(cn_code='7208 90 20', origin='CN', mass_tonnes=3000.0, see_tco2e_per_t=1.370, rvb=1.370, ets_price=72.0)),
    ('steel_hr_tr_500t',          dict(cn_code='7208 90 20', origin='TR', mass_tonnes=500.0,  see_tco2e_per_t=2.100, rvb=1.370, ets_price=85.0)),
    ('alum_unwr_ba_1000t',        dict(cn_code='7601 10 10', origin='BA', mass_tonnes=1000.0, see_tco2e_per_t=1.650, rvb=1.423, ets_price=75.0)),
    ('alum_unwr_ae_4000t',        dict(cn_code='7601 10 10', origin='AE', mass_tonnes=4000.0, see_tco2e_per_t=1.423, rvb=1.423, ets_price=80.0)),
    ('ammonia_dz_2000t',          dict(cn_code='2814 10 00', origin='DZ', mass_tonnes=2000.0, see_tco2e_per_t=1.800, rvb=1.522, ets_price=70.0)),
    ('hydrogen_ma_1000t',         dict(cn_code='2804 10 00', origin='MA', mass_tonnes=1000.0, see_tco2e_per_t=5.500, rvb=5.089, ets_price=75.0)),
    # Exempt origins (EU Member State & Annex III countries: NO, CH, IS)
    ('exempt_eu_de',              dict(cn_code='7208 90 20', origin='DE', mass_tonnes=1000.0, see_tco2e_per_t=1.800, rvb=1.370, ets_price=70.0)),
    ('exempt_annex3_no',          dict(cn_code='7601 10 10', origin='NO', mass_tonnes=1000.0, see_tco2e_per_t=1.650, rvb=1.423, ets_price=75.0)),
    ('exempt_annex3_ch',          dict(cn_code='2523 10 00', origin='CH', mass_tonnes=2000.0, see_tco2e_per_t=0.800, rvb=0.666, ets_price=75.0)),
    ('exempt_zero_emissions',     dict(cn_code='2804 10 00', origin='US', mass_tonnes=500.0,  see_tco2e_per_t=0.0,   rvb=5.089, ets_price=75.0)),
]

POINTS = []
for name, kw in _SPECS:
    amt = _xlsx_cbam(**kw)
    case = {
        'id': name,
        'year': 2026,
        'kind': 'company',
        'jurisdiction': 'SI',
        'sales': 1000000,
        'cn_code': kw['cn_code'],
        'origin': kw['origin'],
        'mass_tonnes': kw['mass_tonnes'],
        'see_tco2e_per_t': kw['see_tco2e_per_t'],
        'rvb': kw['rvb'],
        'ets_price': kw['ets_price'],
        'foreign_carbon_paid': 0.0,
    }
    POINTS.append((case, {'5121': amt}))


def points():
    pts = []
    for c, out in POINTS:
        amt = float(c.get('car_cost') or c.get('rental') or c.get('gross_tax') or c.get('mass_tonnes') or 0.0)
        pts.append(F.pt(c.get('family', 'table'), c, amt, out, note=c.get('id', '')))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.xlsx')
