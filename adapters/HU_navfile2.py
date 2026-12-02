"""Hungary: Motorcycle Registration Tax (Motorkerékpár regisztrációs adó, 2003. évi CX. törvény, Melléklet I. rész 2. és II. rész) for 2026.
Calculator: https://nav.gov.hu/pfile/file?path=/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator/motorkerekpar/motorkerekpar-regisztracios-ado-kalkulator (saved xlsx: raw/HU_navfile2/calc.xlsx).
Base amounts in calc.xlsx reflect 2026 valorized rates (45,000 Ft * 104.3% KSH July 2025 CPI -> 47,000 Ft base).
Heading: 5200:Regisztrációs adó (model gap: HU Lean model only models Gépjárműadó under 5200).
"""
import os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_navfile2'
HEAD = '5200:Regisztrációs adó'
URL = 'https://nav.gov.hu/pfile/file?path=/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator/motorkerekpar/motorkerekpar-regisztracios-ado-kalkulator'

META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Regisztrációs adó - motorkerékpár (Motorcycle registration tax, 2003. évi CX. törvény, 2026 valorized)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'HUF',
    'url': URL,
    'headings': {HEAD: 'Regisztrációs adó - motorkerékpár (HUF)'},
    'families': [
        {'name': 'new_motorcycle_petrol', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2026}},
        {'name': 'used_12m_motorcycle_petrol', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2025}},
        {'name': 'used_48m_motorcycle_petrol', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2022}},
        {'name': 'used_120m_motorcycle_petrol', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2016}},
        {'name': 'ev_motorcycle', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'electric', 'firstRegYear': 2026}},
    ],
    'law_urls': ['https://njt.jog.gov.hu/jogszabaly/2003-110-00-00'],
}

INPUTS = {
    'Teljesítmény (kW)': 'engineKw',
    'Meghajtás': 'fuel (petrol/electric)',
    'Első forgalombahelyezéstől eltelt hónapok': 'extra.ageMonths (0 for new in HU)',
}


def _load_xlsx():
    xlsx_path = os.path.join(F.raw_dir(ID), 'calc.xlsx')
    z = zipfile.ZipFile(xlsx_path)
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall('m:si', ns):
            ss.append(''.join(t.text or '' for t in si.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')))

    def read_sheet(path):
        root = ET.fromstring(z.read(path))
        rows = {}
        for r in root.findall('.//m:row', ns):
            rnum = int(r.attrib['r'])
            cols = {}
            for c in r.findall('m:c', ns):
                ref = c.attrib.get('r', '')
                col = ''.join(ch for ch in ref if ch.isalpha())
                t = c.attrib.get('t')
                v = c.find('m:v', ns)
                if v is not None and v.text is not None:
                    val = ss[int(v.text)] if t == 's' else v.text
                    cols[col] = val
            if cols:
                rows[rnum] = cols
        return rows

    s2 = read_sheet('xl/worksheets/sheet2.xml')
    # Rows 8..12: B=label, D=base HUF (0-10, 11-40, 41-70, 70+, electric)
    kw_table = [int(round(float(s2[rnum]['D']))) for rnum in range(8, 13)]

    s3 = read_sheet('xl/worksheets/sheet3.xml')
    months_mult = {}
    for rnum, row in s3.items():
        if rnum >= 4 and 'A' in row and 'B' in row:
            months_mult[int(row['A'])] = 1.0 - float(row['B'])
    return kw_table, months_mult


def _kw_row(kw, is_ev):
    if is_ev:
        return 4
    if kw <= 10: return 0
    if kw <= 40: return 1
    if kw <= 70: return 2
    return 3


def points():
    kw_table, months_mult = _load_xlsx()
    max_m = max(months_mult)
    specs = [
        ('new_motorcycle_petrol', 0, False, 'petrol', 2026, [5, 10, 11, 25, 40, 41, 55, 70, 71, 100]),
        ('used_12m_motorcycle_petrol', 12, False, 'petrol', 2025, [8, 25, 55, 90]),
        ('used_48m_motorcycle_petrol', 48, False, 'petrol', 2022, [8, 25, 55, 90]),
        ('used_120m_motorcycle_petrol', 120, False, 'petrol', 2016, [8, 25, 55, 90]),
        ('ev_motorcycle', 0, True, 'electric', 2026, [15, 50]),
    ]
    pts = []
    for fam, age_m, is_ev, fuel, reg_yr, kws in specs:
        mult = months_mult[min(age_m, max_m)]
        for kw in kws:
            base = kw_table[_kw_row(kw, is_ev)]
            tax = round(base * mult, 2)
            case = {
                'kind': 'vehicle',
                'vehicleKind': 'motorcycle',
                'fuel': fuel,
                'engineKw': kw,
                'firstRegYear': reg_yr,
                'extra': {'ageMonths': age_m},
            }
            pts.append(F.pt(fam, case, kw, {HEAD: tax}, [10, 40, 70]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calc.xlsx')


def snap(x):
    return int(round(x))
