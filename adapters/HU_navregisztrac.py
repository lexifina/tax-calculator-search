"""Hungary: Registration Tax (Regisztrációs adó, 2003. évi CX. törvény 8. § (5), Melléklet I-II. rész) for 2026.
Calculator: https://nav.gov.hu/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator (saved xlsx: raw/HU_navregisztrac/calc.xlsx).
Base amounts in calc.xlsx reflect 2026 valorized rates (45,000 Ft * 104.3% KSH July 2025 CPI -> 47,000 Ft base).
Heading: 5200:Regisztrációs adó (model gap: HU Lean model only models Gépjárműadó under 5200).
"""
import os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_navregisztrac'
HEAD = '5200:Regisztrációs adó (személygépkocsi)'
URL = 'https://nav.gov.hu/ugyfeliranytu/kalkulatorok/regisztracios-ado-kalkulator'

META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Regisztrációs adó (Vehicle registration tax, 2003. évi CX. törvény, 2026 valorized)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'HUF',
    'url': URL,
    'headings': {HEAD: 'Regisztrációs adó (HUF)'},
    'families': [
        {'name': 'new_env1_hybrid_or_gt14', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2026}},
        {'name': 'used_72m_env2_gt14', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2020}},
        {'name': 'used_60m_env3_12_14', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2021}},
        {'name': 'used_120m_env4_9_11', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2016}},
        {'name': 'used_180m_env5_le8', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'diesel', 'firstRegYear': 2011}},
        {'name': 'ev_5e_5z', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2026}},
    ],
    'law_urls': ['https://njt.jog.gov.hu/jogszabaly/2003-110-00-00'],
}

INPUTS = {
    'Teljesítmény (kW)': 'engineKw',
    'Környezetvédelmi osztály': 'extra.envClass (1..5 or 5E/5Z)',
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
                if v is not None:
                    val = ss[int(v.text)] if t == 's' else v.text
                    cols[col] = val
            if cols:
                rows[rnum] = cols
        return rows

    s2 = read_sheet('xl/worksheets/sheet2.xml')
    # Rows 10..17: B=label, D..H=env 1..5
    kw_table = []
    for rnum in range(10, 18):
        row = s2[rnum]
        vals = {env: int(round(float(row[col]))) for env, col in zip([1, 2, 3, 4, 5], ['D', 'E', 'F', 'G', 'H'])}
        kw_table.append((row['B'], vals))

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
    # Map NAV calc.xlsx column (1..5) to Hungarian environmental class code (huEnvClass):
    # col 1: >14 with firstRegYear > 2020 (or hybrid) -> 15
    # col 2: >14 with firstRegYear <= 2020 -> 15 (reg_yr=2020, 72m in 2026)
    # col 3: 12-14 -> 13; col 4: 9-11 -> 10; col 5: <=8 -> 8
    env_code = {1: 15, 2: 15, 3: 13, 4: 10, 5: 8}
    specs = [
        ('new_env1_hybrid_or_gt14', 1, 0, False, 'petrol', 2026, [60, 90, 110, 130, 160, 200, 280]),
        ('used_72m_env2_gt14', 2, 72, False, 'petrol', 2020, [75, 115, 160]),
        ('used_60m_env3_12_14', 3, 60, False, 'diesel', 2021, [90, 130, 200]),
        ('used_120m_env4_9_11', 4, 120, False, 'diesel', 2016, [80, 120, 180]),
        ('used_180m_env5_le8', 5, 180, False, 'diesel', 2011, [70, 110]),
        ('ev_5e_5z', 1, 0, True, 'electric', 2026, [100, 200]),
    ]
    pts = []
    for fam, env, age_m, is_ev, fuel, reg_yr, kws in specs:
        mult = months_mult[min(age_m, max_m)]
        for kw in kws:
            idx = _kw_row(kw, is_ev)
            base = kw_table[idx][1][env]
            tax = round(base * mult, 2)
            rec = {
                'huFirstRegistrationInHungary': True,
                'ageMonths': age_m,
            }
            if not is_ev:
                rec['huEnvClass'] = env_code[env]
            case = {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': fuel,
                'engineKw': kw,
                'firstRegYear': reg_yr,
                'record': rec,
            }
            pts.append(F.pt(fam, case, kw, {HEAD: tax}, [80, 100, 120, 140, 180, 250]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calc.xlsx')


def snap(x):
    return int(round(x))
