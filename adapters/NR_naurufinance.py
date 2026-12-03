"""Nauru Revenue Office: Annual EST Withholding Tax Summary 2026-2027 (Form A 20% WHT Reconciliation).
URL: https://naurufinance.info/wp-content/uploads/2026/10/Annual-EST-WHT-Tax-Summary-2026-2027-V1-20.xlsx
Fixed-point adapter (b70, 1 Dec 2026).
Workbook cached: raw/NR_naurufinance/Annual-EST-WHT-Tax-Summary-2026-2027-V1-20.xlsx.

Sheet 'Nauru' ('Reconcilation WHT 1 July 2026 to 30 June 2027') computes monthly and annual
Employment & Services Tax (EST) withholding on gross S/W/SF/TA (Salary/Wages/Service Fees/Taxable Allowances)
at a flat 20% (Q10=C10*0.2, ..., AC10=SUM(Q10:AB10); Row 31 '20% EST WITHHOLDING PAYABLE' = C30*0.2).

Employment and Services Tax Act 2014 (consolidated to SL 3 of 2023), Schedule [Sections 11 and 12]:
- (2)(c) / (4)(c) Non-resident individual (other than RPC 30% or Republic/SOE expatriate $20,000 threshold): flat 20%.
- (1) / (3) Resident individual: 0% on $0-$9,240/month ($110,880/year), 20% above $9,240/month (not applied in this 20% WHT reconciliation sheet, which pairs with Form A - 20% WHT).
"""
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NR_naurufinance'
URL = 'https://naurufinance.info/wp-content/uploads/2026/10/Annual-EST-WHT-Tax-Summary-2026-2027-V1-20.xlsx'
XLSX_NAME = 'Annual-EST-WHT-Tax-Summary-2026-2027-V1-20.xlsx'
RATE = 0.20  # Formula in sheet 'Nauru' Q10..AB27 and C31..N31: =C10*0.2

META = {
    'id': ID,
    'country': 'NR',
    'tax': 'employment_and_services_withholding_tax',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'access': 'spreadsheet',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {'1100': 'Employment and Services Tax (20% WHT, EST Act 2014 s.11-12)'},
    'families': [
        {
            'name': 'non_resident_20pct_wht',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'household': {'resident': False, 'nrCategory': 'other'}},
            'edges': [],
        },
    ],
    'extra_inputs': {
        'payee_category': 'resident ($9,240/mo 0% threshold) vs non-resident (20% flat) vs RPC (30%) vs GON/SOE expat ($20k 0% threshold)',
    },
    'note': 'Official 2026-27 Annual EST WHT Summary workbook (Form A 20% reconciliation): flat 20% on gross S/W/SF/TA.',
}

INPUTS = {
    'annual salary/wages/service fees/taxable allowances (AUD)': 'wages',
    'residency': 'resident=False',
}

ANNUAL_AMOUNTS = [0, 12_000, 50_000, 110_880, 150_000, 200_000, 300_000]


def _check_rate_from_xlsx():
    path = os.path.join(F.raw_dir(ID), XLSX_NAME)
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    formulas = {
        c.attrib.get('r'): (c.find(f'{ns}f').text if c.find(f'{ns}f') is not None else None)
        for c in root.iter(f'{ns}c')
    }
    assert formulas.get('Q10') == 'C10*0.2', f"Unexpected Q10 formula: {formulas.get('Q10')}"
    assert formulas.get('C31') == 'C30*0.2', f"Unexpected C31 formula: {formulas.get('C31')}"
    return RATE


def points():
    rate = _check_rate_from_xlsx()
    pts = []
    for w in ANNUAL_AMOUNTS:
        tax = round(w * rate, 2)
        case = {
            'age': 40,
            'married': False,
            'children': [],
            'household': {'resident': False, 'nrCategory': 'other'},
            'wages': w,
        }
        pts.append(F.pt('non_resident_20pct_wht', case, w, {'1100': tax}))
    return F.number(pts)


def extra_points():
    rate = _check_rate_from_xlsx()
    pts = []
    for w in [50_000, 110_880, 150_000]:
        pts.append(F.pt(
            'resident_or_service_payee_wht_sheet',
            {'age': 40, 'wages': w, 'extra': {'payee_category': 'Form A 20% WHT sheet (flat 0.20, no $110,880 resident threshold)'}},
            w,
            {'1100': round(w * rate, 2)},
        ))
    return pts


run = F.runner(ID, points, raw_name=XLSX_NAME)
