"""Slovenia FURS CBAM Calculator - Excel 2019 and older edition (2026 definitive period).

Official workbook: raw/SI_fukalkulator2/KalkulatorCBAM_Excel_2019_in_starejse.xlsx
('Kalkulator Dejanski', 'Parametri', 'RVb')
Verified 2026 formulas from workbook XML:
- Parametri!A5:C5: Leto=2026, MSKF=1, CBAM=0.975 (free allocation adjustment factor)
- Kalkulator Dejanski!V8 = IF(B8="2710 00 00", 0, IF(OR(EU, AnnexIII), "Izvzeta država",
    (ROUND(SEE,5) - RVb * MSKF * CBAM) * ROUND(mass,5)))
- Kalkulator Dejanski!V3 = ROUND(SUM(V8:V999901), 0)  [whole CBAM certificates]
- Kalkulator Dejanski!V4 = V3 * V2                     [total EUR at ETS price V2]
"""

from decimal import Decimal, ROUND_HALF_UP
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SI_fukalkulator2'
URL = 'https://www.fu.gov.si/fileadmin/Internet/Drugo/Posebna_podrocja/CBAM/Opis/KalkulatorCBAM_Excel_2019_in_starejse.xlsx'
XLSX_PATH = os.path.join(F.raw_dir(ID), 'KalkulatorCBAM_Excel_2019_in_starejse.xlsx')

META = {
    'id': ID,
    'country': 'SI',
    'url': URL,
    'tax': 'CBAM Carbon Border Adjustment Mechanism (Excel 2019 edition, Regulation (EU) 2023/956, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'excel',
    'points': True,
    'currency': 'EUR',
    'case_kind': 'company',
    'headings': {
        '5121': 'CBAM certificates cost (EUR)',
    },
    'families': [
        {'name': 'cbam_cement_steel_other'},
        {'name': 'cbam_exempt'},
    ],
    'notes': (
        'Fixed points evaluated from official FURS KalkulatorCBAM_Excel_2019_in_starejse.xlsx '
        '(Parametri 2026: MSKF=1, CBAM=0.975; RVb benchmarks; V3=ROUND(SUM(V8:V999901),0), V4=V3*V2).'
    ),
}

_EXEMPT_ORIGINS = {
    'AT', 'BE', 'BG', 'CY', 'CZ', 'DE', 'DK', 'EE', 'ES', 'FI', 'FR', 'GR',
    'HR', 'HU', 'IE', 'IT', 'LT', 'LU', 'LV', 'MT', 'NL', 'PL', 'PT', 'RO',
    'SE', 'SI', 'SK', 'IS', 'LI', 'NO', 'CH',
}

_NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def _load_2026_params():
    """Read 2026 MSKF and CBAM free-allocation factor directly from Parametri sheet."""
    with zipfile.ZipFile(XLSX_PATH) as zf:
        root = ET.fromstring(zf.read('xl/worksheets/sheet8.xml'))
        for row in root.findall('.//m:sheetData/m:row', _NS):
            vals = {}
            for c in row.findall('m:c', _NS):
                ref = c.attrib.get('r', '')
                col = ''.join(ch for ch in ref if ch.isalpha())
                v = c.find('m:v', _NS)
                if v is not None and v.text is not None:
                    vals[col] = v.text
            if vals.get('A') == '2026':
                return float(vals['B']), float(vals['C'])
    raise RuntimeError('2026 row not found in Parametri sheet of ' + XLSX_PATH)


def _excel_round(val: float, digits: int = 0) -> float:
    q = Decimal('1') if digits == 0 else Decimal('1.' + '0' * digits)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


def _xlsx_cbam(cn_code, origin, mass_tonnes, see_tco2e_per_t, rvb, ets_price, mskf, free_alloc):
    if cn_code == '2710 00 00' or origin in _EXEMPT_ORIGINS or see_tco2e_per_t <= 0:
        return 0.0
    v8 = (_excel_round(see_tco2e_per_t, 5) - rvb * mskf * free_alloc) * _excel_round(mass_tonnes, 5)
    certs = _excel_round(max(0.0, v8), 0)
    return float(certs * ets_price)


# RVb benchmarks read verbatim from the RVb sheet of KalkulatorCBAM_Excel_2019_in_starejse.xlsx
_SPECS = [
    ('cbam_cement_steel_other', dict(cn_code='2523 10 00', origin='TR', mass_tonnes=4000.0, see_tco2e_per_t=0.666, rvb=0.666, ets_price=70.0)),
    ('cbam_cement_steel_other', dict(cn_code='2523 10 00', origin='EG', mass_tonnes=1000.0, see_tco2e_per_t=0.850, rvb=0.666, ets_price=75.0)),
    ('cbam_cement_steel_other', dict(cn_code='2523 21 00', origin='CN', mass_tonnes=2000.0, see_tco2e_per_t=0.950, rvb=0.859, ets_price=80.0)),
    ('cbam_cement_steel_other', dict(cn_code='7208 90 20', origin='IN', mass_tonnes=1000.0, see_tco2e_per_t=1.800, rvb=1.370, ets_price=70.0)),
    ('cbam_cement_steel_other', dict(cn_code='7208 90 20', origin='TR', mass_tonnes=2000.0, see_tco2e_per_t=1.370, rvb=1.370, ets_price=80.0)),
    ('cbam_cement_steel_other', dict(cn_code='7601 10 10', origin='CN', mass_tonnes=1000.0, see_tco2e_per_t=2.100, rvb=1.423, ets_price=75.0)),
    ('cbam_cement_steel_other', dict(cn_code='2804 10 00', origin='UA', mass_tonnes=500.0,  see_tco2e_per_t=6.000, rvb=5.089, ets_price=70.0)),
    ('cbam_cement_steel_other', dict(cn_code='2814 10 00', origin='DZ', mass_tonnes=1000.0, see_tco2e_per_t=1.900, rvb=1.522, ets_price=85.0)),
    ('cbam_exempt',             dict(cn_code='7208 90 20', origin='DE', mass_tonnes=1000.0, see_tco2e_per_t=1.800, rvb=1.370, ets_price=70.0)),
    ('cbam_exempt',             dict(cn_code='7601 10 10', origin='CH', mass_tonnes=1000.0, see_tco2e_per_t=2.000, rvb=1.423, ets_price=75.0)),
    ('cbam_exempt',             dict(cn_code='2710 00 00', origin='US', mass_tonnes=1000.0, see_tco2e_per_t=1.500, rvb=0.666, ets_price=70.0)),
    ('cbam_exempt',             dict(cn_code='2523 10 00', origin='TR', mass_tonnes=1000.0, see_tco2e_per_t=0.0,   rvb=0.666, ets_price=70.0)),
]


def points(year=2026):
    mskf, free_alloc = _load_2026_params()
    pts = []
    for fam, spec in _SPECS:
        case = dict(spec, mskf=mskf, free_alloc_factor=free_alloc)
        val = _xlsx_cbam(
            spec['cn_code'], spec['origin'], spec['mass_tonnes'],
            spec['see_tco2e_per_t'], spec['rvb'], spec['ets_price'],
            mskf, free_alloc,
        )
        note = (
            f"cn={spec['cn_code']} origin={spec['origin']} mass={spec['mass_tonnes']}t "
            f"SEE={spec['see_tco2e_per_t']} RVb={spec['rvb']} ETS={spec['ets_price']}EUR"
        )
        pts.append(F.pt(fam, case, spec['mass_tonnes'], {'5121': val}, (), note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='KalkulatorCBAM_Excel_2019_in_starejse.xlsx')
