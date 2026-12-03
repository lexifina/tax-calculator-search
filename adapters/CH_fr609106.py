"""Switzerland (Fribourg / FR): Calculette provision pour impôt - Personnes morales 2026.
URL: https://www.fr.ch/document/609106
Workbook saved once: raw/CH_fr609106/calculette-pm-2026.xlsx.
Evaluates the 2026 formulas of sheet 'PM' (with Ville de Fribourg BFS 2196 rates from
sheets 'taux 2026 communes' = 80% and 'taux 2026 cath.'/'taux 2026 réf.' = 10%, total 90%).
In sheet 'PM', taxable profit E25 = C26 - D41 - D22 - D30 - D36 - D45 is circular
(taxes are deductible from pre-tax profit C26); fixed-point iteration reproduces Excel's
iterative calculation to exact convergence.
Headings:
  1200: Impôt cantonal, communal/paroissial, taxe sociale et IFD sur le bénéfice (FR, 2026)
  4200: Impôt cantonal et communal/paroissial sur le capital après imputation (FR, 2026)
"""
import math, os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr609106'
URL = 'https://www.fr.ch/document/609106'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg impôt cantonal, communal, paroissial et fédéral des personnes morales (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'company',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1200': 'Impôt sur le bénéfice (cantonal, communal/paroissial Fribourg, taxe sociale et IFD, 2026)',
        '4200': 'Impôt sur le capital net après imputation (cantonal et communal/paroissial Fribourg, 2026)',
    },
    'families': [
        {
            'name': 'company_capital_500k',
            'income_key': 'profit',
            'case': {'kind': 'company', 'region': 'FR', 'capital': 500000},
        },
        {
            'name': 'company_capital_0',
            'income_key': 'profit',
            'case': {'kind': 'company', 'region': 'FR', 'capital': 0},
        },
    ],
    'range': [10000, 10000000],
    'step': 10000,
    'edges': [12500, 15000, 50000, 100000, 500000, 1000000],
}

INPUTS = {
    'PM!C26 (Bénéfice avant impôt)': 'profit (CHF)',
    'PM!C14 (Capital imposable)': 'capital (CHF; 500000 or 0)',
    'PM!C6 (Période fiscale)': '2026',
    'PM!C36 (Taux commune et paroisse)': '0.90 (Ville de Fribourg BFS 2196: 80% commune + 10% paroisse)',
}

PROFITS = [10_000, 12_500, 15_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 5_000_000, 10_000_000]


def _load_workbook_params():
    xlsx_path = os.path.join(F.raw_dir(ID), 'calculette-pm-2026.xlsx')
    if not os.path.isfile(xlsx_path):
        raise FileNotFoundError(f'Missing {xlsx_path}')
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(xlsx_path) as zf:
        ss = [''.join(si.itertext()) for si in ET.fromstring(zf.read('xl/sharedStrings.xml')).findall('.//m:si', ns)]
        wb_xml = ET.fromstring(zf.read('xl/workbook.xml'))
        rels_xml = ET.fromstring(zf.read('xl/_rels/workbook.xml.rels'))
        rel_map = {el.attrib['Id']: el.attrib['Target'] for el in rels_xml}
        sheet_paths = {}
        r_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
        for sh in wb_xml.findall('.//m:sheet', ns):
            sheet_paths[sh.attrib['name']] = 'xl/' + rel_map[sh.attrib[r_ns]].lstrip('/')

        def read_cells(name):
            root = ET.fromstring(zf.read(sheet_paths[name]))
            out = {}
            for c in root.findall('.//m:c', ns):
                r = c.attrib.get('r')
                t = c.attrib.get('t')
                v = c.find('m:v', ns)
                val = ss[int(v.text)] if (t == 's' and v is not None) else (v.text if v is not None else None)
                out[r] = val
            return out

        pm = read_cells('PM')
        comm = read_cells('taux 2026 communes')
        cath = read_cells('taux 2026 cath.')

    cap_rate_ord = float(pm['C15'])      # 0.001 (art. 121 al. 1 LICD)
    cant_cit_rate = float(pm['C27'])     # 0.04
    ifd_rate = float(pm['C39'])          # 0.085
    social_rate = float(pm['C45'])       # 0.085 (8.5% of cantonal CIT)

    # Look up Ville de Fribourg (BFS 2196) communal and parish coefficients
    comm_coeff = None
    for row in range(1, 250):
        if str(comm.get(f'A{row}', '')).strip() == '2196':
            comm_coeff = float(comm[f'C{row}']) / 100.0
            break
    parish_coeff = None
    for row in range(1, 250):
        if str(cath.get(f'B{row}', '')).strip() == '2196':
            parish_coeff = float(cath[f'E{row}']) / 100.0
            break
    if comm_coeff is None or parish_coeff is None:
        raise RuntimeError('Failed to locate BFS 2196 (Fribourg) rates in workbook')

    return cap_rate_ord, cant_cit_rate, ifd_rate, social_rate, comm_coeff + parish_coeff


def _eval_pm(profit_before_tax, capital, params):
    cap_rate_ord, cant_cit_rate, ifd_rate, social_rate, c36 = params
    # Capital tax (ordinary assets 100%: C10=0, C11=1, C12=1)
    d20 = round(capital * cap_rate_ord)

    # Solve circular reference PM!E25 = C26 - D41 - D22 - D30 - D36 - D45
    # Start from continuous approximation, then iterate workbook's exact formulas.
    e25 = float(profit_before_tax)
    for _ in range(80):
        floor100 = math.floor(e25 / 100.0) * 100.0 if e25 > 0 else 0.0
        d30 = floor100 * cant_cit_rate if (e25 * cant_cit_rate) > 4.0 else 0.0
        d21 = min(d20, d30)
        d22 = d20 - d21
        d34 = d22 + d30
        d36 = d34 * c36
        d41 = floor100 * ifd_rate if (e25 * ifd_rate) > 8.5 else 0.0
        d45 = d30 * social_rate
        new_e25 = profit_before_tax - d41 - d22 - d30 - d36 - d45
        if abs(new_e25 - e25) < 1e-9:
            e25 = new_e25
            break
        e25 = 0.5 * e25 + 0.5 * new_e25

    # Final exact pass at converged E25
    floor100 = math.floor(e25 / 100.0) * 100.0 if e25 > 0 else 0.0
    d30 = floor100 * cant_cit_rate if (e25 * cant_cit_rate) > 4.0 else 0.0
    d21 = min(d20, d30)
    d22 = d20 - d21
    d41 = floor100 * ifd_rate if (e25 * ifd_rate) > 8.5 else 0.0
    d45 = d30 * social_rate

    profit_tax = round(d30 * (1.0 + c36) + d41 + d45, 2)
    capital_tax = round(d22 * (1.0 + c36), 2)
    return profit_tax, capital_tax


def points():
    params = _load_workbook_params()
    pts = []
    for fam_name, cap in [('company_capital_500k', 500_000), ('company_capital_0', 0)]:
        for p in PROFITS:
            cit, cap_t = _eval_pm(p, cap, params)
            case = {'kind': 'company', 'region': 'FR', 'capital': cap, 'profit': p}
            pts.append(F.pt(fam_name, case, p, {'1200': cit, '4200': cap_t}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='calculette-pm-2026.xlsx')


if __name__ == '__main__':
    for pt in points():
        print(pt)
