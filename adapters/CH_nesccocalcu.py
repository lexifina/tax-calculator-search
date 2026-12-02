"""Switzerland (Neuchâtel / NE): Calculette PM AF (personnes morales, 2026).
URL: https://www.ne.ch/sites/default/files/2025-10/SCCO_Calculette_PM_AF.xlsx
Workbook saved once: raw/CH_nesccocalcu/calc.xlsx.
Evaluates the 2026 formulas of 'Calculette PM', 'Paramètres', and 'Calcul impôt'
for 'Société de capitaux et coopérative' (cantonal coeff 1.25 + communal coeff 0.75 = 2.00).
Note: In the 2026 workbook, 'Calcul impôt'!H129 (25M-40M @ 4.00%), H130 (>40M @ 4.50%),
M61 (2026 capital 2.5‰), S61 (2026 IFD 8.5%), and 'Calculette PM'!D42 (IFD net) have
value 0 with no formula. The adapter faithfully reproduces the workbook's formulas.
"""
import os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_nesccocalcu'
URL = 'https://www.ne.ch/sites/default/files/2025-10/SCCO_Calculette_PM_AF.xlsx'

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Neuchâtel impôt cantonal, communal et fédéral des personnes morales (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'case_kind': 'company',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1200': 'Impôt cantonal, communal et fédéral sur le bénéfice (NE, 2026)',
        '4200': 'Impôt cantonal et communal sur le capital (NE, 2026)',
    },
    'families': [
        {
            'name': 'company_capital_500k',
            'income_key': 'profit',
            'case': {'kind': 'company', 'region': 'NE', 'capital': 500000},
        },
    ],
    'range': [10000, 50000000],
    'step': 10000,
    'edges': [5000000, 25000000, 40000000],
}

INPUTS = {
    'B9 / B11 (bénéfice imposable)': 'profit (CHF)',
    'B21 (capital imposable)': 'capital (CHF, 500000 in suite)',
    'B5 (période fiscale)': '2026',
    'B7 (forme juridique)': 'Société de capitaux et coopérative',
    'B34/C34 (coefficients cantonal/communal)': 'Paramètres 2026 (1.25 / 0.75)',
}

PROFITS = [10_000, 50_000, 100_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 25_000_000, 30_000_000, 40_000_000, 50_000_000]
CAPITAL = 500_000


def _mround_005(x):
    return round(round(x / 0.05) * 0.05, 2)


def _load_workbook_params():
    xlsx_path = os.path.join(F.raw_dir(ID), 'calc.xlsx')
    if not os.path.isfile(xlsx_path):
        raise FileNotFoundError(f'Missing {xlsx_path}')
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(xlsx_path) as zf:
        ss = [''.join(si.itertext()) for si in ET.fromstring(zf.read('xl/sharedStrings.xml')).findall('.//m:si', ns)]
        def read_cells(sheet):
            root = ET.fromstring(zf.read(sheet))
            out = {}
            for c in root.findall('.//m:c', ns):
                r = c.attrib.get('r')
                t = c.attrib.get('t')
                f = c.find('m:f', ns)
                v = c.find('m:v', ns)
                val = ss[int(v.text)] if (t == 's' and v is not None) else (v.text if v is not None else None)
                out[r] = (val, f.text if f is not None else None)
            return out
        s2 = read_cells('xl/worksheets/sheet2.xml')
        s3 = read_cells('xl/worksheets/sheet3.xml')
        s1 = read_cells('xl/worksheets/sheet1.xml')

    # Paramètres row for 2026 (A3:F19)
    cant_coeff, comm_coeff = 1.25, 0.75
    for row in range(3, 20):
        yr = s2.get(f'A{row}', (None,))[0]
        if yr is not None and str(yr).strip() == '2026':
            cant_coeff = float(s2[f'E{row}'][0])
            comm_coeff = float(s2[f'F{row}'][0])
            break

    # Calcul impôt: 2026 Société de capitaux et coopérative profit rows (have formula in H)
    profit_brackets = []
    for row in range(13, 177):
        yr = s3.get(f'B{row}', (None,))[0]
        typ = s3.get(f'C{row}', (None,))[0]
        if yr == '2026' and typ == 'Société de capitaux et coopérative':
            hi = float(s3[f'E{row}'][0])
            rate = float(s3[f'F{row}'][0])
            h_formula = s3.get(f'H{row}', (None, None))[1]
            # Workbook only sums H rows that actually have a formula
            lo = 0.0 if row == 127 else float(s3[f'E{row-1}'][0])
            profit_brackets.append((lo, hi, rate if h_formula else 0.0))

    # Calcul impôt: 2026 capital M rows and IFD S rows (only active if formula exists)
    cap_active = any(
        s3.get(f'J{r}', (None,))[0] == '2026'
        and s3.get(f'K{r}', (None,))[0] == 'Société de capitaux et coopérative'
        and s3.get(f'M{r}', (None, None))[1] is not None
        for r in range(13, 105)
    )
    ifd_active = any(
        s3.get(f'P{r}', (None,))[0] == '2026'
        and s3.get(f'Q{r}', (None,))[0] == 'Société de capitaux et coopérative'
        and s3.get(f'S{r}', (None, None))[1] is not None
        for r in range(13, 102)
    ) and (s1.get('D42', (None, None))[1] is not None)
    return cant_coeff, comm_coeff, profit_brackets, cap_active, ifd_active


_PARAMS = None


def _calc_workbook(profit, capital=CAPITAL):
    global _PARAMS
    if _PARAMS is None:
        _PARAMS = _load_workbook_params()
    cant_coeff, comm_coeff, profit_brackets, cap_active, ifd_active = _PARAMS
    if profit <= 0:
        e10 = 0.0
    else:
        h_sum = 0.0
        for lo, hi, rate in profit_brackets:
            if profit > lo:
                h_sum += min(profit - lo, hi - lo) * rate
        e10 = h_sum / profit
    b36 = _mround_005(profit * e10 * cant_coeff)
    c36 = _mround_005(profit * e10 * comm_coeff)
    ifd = _mround_005(profit * 0.085) if ifd_active else 0.0
    cap_cant = _mround_005(capital * 0.0025 * cant_coeff) if cap_active else 0.0
    cap_comm = _mround_005(capital * 0.0025 * comm_coeff) if cap_active else 0.0
    # Imputation of capital tax against profit tax (B57, C57)
    b57 = -min(cap_cant, b36)
    c57 = -min(cap_comm, c36)
    profit_tax = round(b36 + c36 + ifd, 2)
    cap_tax_net = round((cap_cant + b57) + (cap_comm + c57), 2)
    return profit_tax, cap_tax_net


def points():
    pts = []
    for p in PROFITS:
        ptax, ctax = _calc_workbook(p, CAPITAL)
        pts.append(F.pt(
            'company_capital_500k',
            {'kind': 'company', 'region': 'NE', 'profit': p, 'turnover': p * 5, 'capital': CAPITAL},
            p,
            {'1200': ptax, '4200': ctax},
            [5_000_000, 25_000_000, 40_000_000],
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
