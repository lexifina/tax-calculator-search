"""Switzerland (Vaud / VD): Impôt à la source 2026 - Tarif G (revenus acquis en compensation).
URL: https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/2026_G.pdf
Fixed-point adapter. Source saved once: raw/CH_vd2026gpdf/source.txt.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vd2026gpdf'
HEAD = '1100'
URL = 'https://www.vd.ch/fileadmin/user_upload/organisation/dfin/aci/fichiers_pdf/2026_G.pdf'
AMOUNTS = [21600, 24000, 30000, 36000, 48000, 60000, 72000, 90000, 120000, 180000, 240000, 360000, 600000, 1200000, 1500000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Vaud impôt à la source (Tarif G, revenus acquis en compensation, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Impôt à la source annuel (Tarif G, VD, 2026)'},
    'families': [
        {'name': 'replacement_G', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'region': 'VD'}}},
    ],
    'range': [AMOUNTS[0], AMOUNTS[-1]],
    'step': 600,
    'edges': [1200001],
    'note': 'Vaud 2026 Tarif G: taux appliqué au revenu brut acquis en compensation, retenue arrondie aux 5 ct.',
}

INPUTS = {
    'revenus bruts acquis en compensation (annuel)': 'wages (CHF/an)',
    'canton': 'household.region (VD)',
}


def _load_rows():
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(src, encoding='utf-8') as f:
        text = f.read()
    rows = []
    for m in re.finditer(r"(\d[\d']*)\s+à\s+(\d[\d']*)\s+\d[\d']*\s+à\s+\d[\d']*\s+(\d+\.\d{2})", text):
        lo = int(m.group(1).replace("'", ""))
        hi = int(m.group(2).replace("'", ""))
        rows.append((lo, hi, float(m.group(3))))
    top = None
    m2 = re.search(r"Dès\s+(\d[\d']*)\s+Dès\s+\d[\d']*\s+(\d+\.\d{2})", text)
    if m2:
        top = (int(m2.group(1).replace("'", "")), float(m2.group(2)))
    return rows, top


def _lookup(rows, top, amt):
    if top and amt >= top[0]:
        return top[1]
    for lo, hi, rate in rows:
        if lo <= amt <= hi:
            return rate
    raise ValueError(f'amount {amt} out of range for {ID}')


def points():
    rows, top = _load_rows()
    pts = []
    for amt in AMOUNTS:
        rate = _lookup(rows, top, amt)
        # Vaud official footnote: retenue arrondie aux 5 ct.
        tax = round(round((amt * rate / 100.0) * 20.0) / 20.0, 2)
        case = {'age': 40, 'married': False, 'children': [], 'wages': amt, 'household': {'region': 'VD'}}
        pts.append(F.pt('replacement_G', case, amt, {HEAD: tax}, edges=META['edges'], note=f'G rate={rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
