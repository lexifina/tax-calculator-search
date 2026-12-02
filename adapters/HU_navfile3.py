"""Hungary: Passenger Car Registration Tax (Személygépkocsi regisztrációs adó, 2003. évi CX. törvény, Melléklet I. rész 1. és II. rész) for 2026.
Calculator: https://nav.gov.hu/pfile/file?path=/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator/szemelygepjarmu/szemelygepjarmu-regisztracios-ado-kalkulator (saved xlsx: raw/HU_navfile3/calc.xlsx).
Base amounts in calc.xlsx reflect 2026 valorized rates (45,000 Ft * 104.3% KSH July 2025 CPI -> 47,000 Ft base per 8. § (5)).
Heading: 5200:Regisztrációs adó (model gap: HU Lean model only models Gépjárműadó under 5200).
"""
import os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_navfile3'
HEAD = '5200:Regisztrációs adó'
URL = 'https://nav.gov.hu/pfile/file?path=/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator/szemelygepjarmu/szemelygepjarmu-regisztracios-ado-kalkulator'

META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Regisztrációs adó - személygépkocsi (Passenger car registration tax, 2003. évi CX. törvény, 2026 valorized)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'HUF',
    'url': URL,
    'headings': {HEAD: 'Regisztrációs adó - személygépkocsi (HUF)'},
    'families': [
        {'name': 'new_car_euro6_post2020_or_hybrid', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'euroClass': 'euro6', 'firstRegYear': 2026}},
        {'name': 'used_12m_car_euro5', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'euroClass': 'euro5', 'firstRegYear': 2025}},
        {'name': 'used_48m_car_euro4', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'euroClass': 'euro4', 'firstRegYear': 2022}},
        {'name': 'used_120m_car_euro2', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'euroClass': 'euro2', 'firstRegYear': 2016}},
        {'name': 'ev_car_5E_5Z', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2026}},
    ],
    'law_urls': ['https://njt.jog.gov.hu/jogszabaly/2003-110-00-00'],
}

INPUTS = {
    'Teljesítmény (kW)': 'engineKw',
    'Környezetvédelmi osztály': 'euroClass / fuel (D=post-2020 >14 or hybrid, E=>14, F=12-14, G=9-11, H=<=8, 5E/5Z=EV)',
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
    # Rows 10..17: B=label, D..H = env class cols 1..5
    kw_table = []
    for rnum in range(10, 18):
        kw_table.append([int(round(float(s2[rnum][col]))) for col in ['D', 'E', 'F', 'G', 'H']])

    s3 = read_sheet('xl/worksheets/sheet3.xml')
    months_mult = {}
    for rnum, row in s3.items():
        if rnum >= 4 and 'A' in row and 'B' in row:
            months_mult[int(row['A'])] = 1.0 - float(row['B'])
    return kw_table, months_mult


def _kw_row(kw, is_ev):
    if is_ev:
        return 7
    if kw <= 80: return 0
    if kw <= 100: return 1
    if kw <= 120: return 2
    if kw <= 140: return 3
    if kw <= 180: return 4
    if kw <= 250: return 5
    return 6


def points():
    kw_table, months_mult = _load_xlsx()
    max_m = max(months_mult)
    specs = [
        # (fam, col_idx, age_m, is_ev, fuel, euro, reg_yr, kws)
        ('new_car_euro6_post2020_or_hybrid', 0, 0, False, 'petrol', 'euro6', 2026, [60, 80, 81, 100, 101, 120, 121, 140, 141, 180, 181, 250, 251, 300]),
        ('used_12m_car_euro5', 1, 12, False, 'petrol', 'euro5', 2025, [70, 95, 115, 130, 160, 220, 280]),
        ('used_48m_car_euro4', 2, 48, False, 'diesel', 'euro4', 2022, [70, 115, 160, 260]),
        ('used_120m_car_euro2', 3, 120, False, 'diesel', 'euro2', 2016, [70, 115, 160, 260]),
        ('ev_car_5E_5Z', 0, 0, True, 'electric', 'euro6', 2026, [100, 200]),
    ]
    pts = []
    for fam, col_idx, age_m, is_ev, fuel, euro, reg_yr, kws in specs:
        mult = months_mult[min(age_m, max_m)]
        for kw in kws:
            base = kw_table[_kw_row(kw, is_ev)][col_idx]
            tax = round(base * mult, 2)
            case = {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': fuel,
                'euroClass': euro,
                'engineKw': kw,
                'firstRegYear': reg_yr,
                'extra': {'ageMonths': age_m},
            }
            pts.append(F.pt(fam, case, kw, {HEAD: tax}, [80, 100, 120, 140, 180, 250]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calc.xlsx')


def snap(x):
    return int(round(x))
