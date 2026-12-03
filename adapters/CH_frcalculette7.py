"""Switzerland (Fribourg / FR): Imposition séparée des prestations en capital 2026.
URL: https://www.fr.ch/sites/default/files/2026-01/calculette-impot-sur-les-prestations-en-capital-2026.xlsx
Workbook saved once: raw/CH_frcalculette7/page.bin (xlsx).
Evaluates the 2026 formulas of sheets 'IPC' and 'Paramètres' (art. 39 LICD & art. 38 LIFD,
Etat au 01.01.2026) for Ville de Fribourg (BFS 2196: communal coeff 0.80, parish coeff 0.00).
Heading 1100: Impôts totaux (impôt cantonal, communal Fribourg et fédéral direct sur prestation en capital).
"""
import io, math, os, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_frcalculette7'
URL = 'https://www.fr.ch/sites/default/files/2026-01/calculette-impot-sur-les-prestations-en-capital-2026.xlsx'

# Ville de Fribourg (BFS 2196) 2026 communal tax coefficient (80% of basic cantonal tax);
# parish coefficient = 0 (no church tax).
COMMUNE_COEFF = 0.80
PARISH_COEFF = 0.0

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Fribourg imposition séparée des prestations en capital (art. 39 LICD & art. 38 LIFD, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'spreadsheet',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {
        '1100': 'Impôts totaux sur prestation en capital (cantonal, communal Fribourg 80%, IFD 2026)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'pension',
            'case': {'age': 65, 'married': False, 'children': [], 'household': {'region': 'FR'}},
        },
        {
            'name': 'married',
            'income_key': 'pension',
            'case': {'age': 65, 'married': True, 'children': [], 'household': {'region': 'FR'}},
        },
    ],
    'range': [5000, 1000000],
    'step': 10000,
    'edges': [10000, 20000, 50000, 100000, 150000, 200000, 500000],
}

INPUTS = {
    'IPC!B6 (Prestation touchée)': 'pension (lump-sum capital benefit, CHF)',
    'IPC!B16 (Coefficient cantonal)': '1.0',
    'IPC!B17 (Coefficient communal)': '0.80 (Ville de Fribourg 2026)',
    'IPC!B18 (Coefficient paroissial)': '0.0 (sans impôt paroissial)',
    'Colonne D / E': 'single (D) / married (E)',
}

AMOUNTS = [5_000, 10_000, 15_000, 20_000, 50_000, 100_000, 150_000, 200_000, 300_000, 500_000, 1_000_000]


def _round_005(x):
    # Excel ROUND(x * 20, 0) / 20 (half away from zero)
    return math.floor(x * 20.0 + 0.5) / 20.0


def _floor_005(x):
    # Excel FLOOR(x, 0.05)
    return math.floor(x * 20.0 + 1e-12) / 20.0


def _load_params():
    path = os.path.join(F.raw_dir(ID), 'page.bin')
    if not os.path.isfile(path):
        raise FileNotFoundError(f'Missing {path}')
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as zf:
        wb_xml = ET.fromstring(zf.read('xl/workbook.xml'))
        rels_xml = ET.fromstring(zf.read('xl/_rels/workbook.xml.rels'))
        rel_map = {el.attrib['Id']: el.attrib['Target'] for el in rels_xml}
        r_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
        sheet_paths = {sh.attrib['name']: 'xl/' + rel_map[sh.attrib[r_ns]].lstrip('/') for sh in wb_xml.findall('.//m:sheet', ns)}
        root = ET.fromstring(zf.read(sheet_paths['Paramètres']))
        cells = {}
        for c in root.findall('.//m:c', ns):
            v = c.find('m:v', ns)
            if v is not None:
                cells[c.attrib['r']] = v.text

    threshold = float(cells['D6'])         # 10000
    married_ded = float(cells['D8'])       # 10000
    rates = [float(cells[f'A{r}']) for r in range(14, 19)]   # [0.01, 0.02, 0.03, 0.04, 0.05]
    widths = [float(cells[f'B{r}']) for r in range(14, 18)]  # [50000, 50000, 50000, 50000]

    ifd_single = []
    for r in range(37, 48):
        if f'A{r}' in cells:
            ifd_single.append((float(cells[f'A{r}']), float(cells[f'B{r}']), float(cells[f'C{r}'])))
    ifd_married = []
    for r in range(53, 68):
        if f'A{r}' in cells:
            ifd_married.append((float(cells[f'A{r}']), float(cells[f'B{r}']), float(cells[f'C{r}'])))

    return threshold, married_ded, rates, widths, ifd_single, ifd_married


def _vlookup_ifd(income_floor100, table):
    row = table[0]
    for r in table:
        if r[0] <= income_floor100:
            row = r
        else:
            break
    base_inc, base_tax, rate_per_100 = row
    return base_tax + (income_floor100 - base_inc) / 100.0 * rate_per_100


def _eval_ipc(amount, married, params):
    threshold, married_ded, rates, widths, ifd_single, ifd_married = params
    # Cantonal taxable base (IPC!D12 / E12)
    base = max(amount - (married_ded if married else 0.0), 0.0)
    taxable = math.floor(base / 100.0) * 100.0

    # Progressive cantonal tax (Paramètres!A25 / B25)
    if taxable < threshold:
        raw_cant = 0.0
    else:
        rem = taxable
        raw_cant = 0.0
        for rate, width in zip(rates[:-1], widths):
            chunk = min(rem, width)
            raw_cant += chunk * rate
            rem -= chunk
            if rem <= 0:
                break
        if rem > 0:
            raw_cant += rem * rates[-1]

    d16 = _round_005(raw_cant)
    d17 = _round_005(d16 * COMMUNE_COEFF)
    d18 = _round_005(d16 * PARISH_COEFF)
    fr_total = d16 + d17 + d18

    # Direct federal tax (IPC!D30 / E30): 1/5 of ordinary IFD 2026 tariff
    ifd_base = math.floor(amount / 100.0) * 100.0
    if married:
        ord_ifd = _vlookup_ifd(ifd_base, ifd_married)
        ifd_tax = _floor_005(ord_ifd) / 5.0
    else:
        ord_ifd = _vlookup_ifd(ifd_base, ifd_single)
        ifd_tax = _round_005(_floor_005(ord_ifd) / 5.0)

    return round(fr_total + ifd_tax, 2)


def points():
    params = _load_params()
    pts = []
    for fam_name, married in [('single', False), ('married', True)]:
        for amt in AMOUNTS:
            tax = _eval_ipc(amt, married, params)
            case = {'age': 65, 'married': married, 'children': [], 'region': 'FR', 'pension': amt}
            pts.append(F.pt(fam_name, case, amt, {'1100': tax}))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.bin')


if __name__ == '__main__':
    for pt in points():
        print(pt)
