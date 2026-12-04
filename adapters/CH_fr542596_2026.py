"""Switzerland (Fribourg / FR): Autres barèmes de l'impôt à la source dès 2025 (in force 2026).

Official source: https://www.fr.ch/document/542596 (saved in raw/CH_fr542596/source.txt).
Listed under "Barèmes actuels" on https://www.fr.ch/impots/impot-a-la-source/baremes-et-calculs-de-limpot-a-la-source
("Autres barèmes dès 2025 PDF", applicable from 2025 onward including 2026).
Covers progressive withholding tax schedules on lump-sum capital benefits (prestations en capital):
  - J1: personnes seules sans charge d'entretien (brackets up to CHF 750,000 and above)
  - J2: personnes mariées / charges d'entretien (0.00% on first CHF 10,000 gross, brackets up to CHF 900,000 and above)
Fixed-point adapter.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fr542596_2026'
RAW_ID = 'CH_fr542596'
HEAD = '1100:Impôt à la source sur prestations en capital'
URL = 'https://www.fr.ch/document/542596'

AMOUNTS_J1 = [10000, 25000, 50000, 75000, 100000, 125000, 150000, 200000, 500000, 750000, 1000000]
AMOUNTS_J2 = [10000, 25000, 50000, 60000, 75000, 100000, 110000, 125000, 150000, 160000, 210000, 500000, 900000, 1000000]

META = {
    'id': ID,
    'country': 'CH',
    'tax': "Fribourg impôt à la source sur prestations en capital (Barèmes J1/J2, dès 2025 en vigueur 2026)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: "Fribourg impôt à la source sur prestations en capital (J1/J2, 2026)"},
    'families': [
        {
            'name': 'single_J1',
            'income_key': 'wages',
            'case': {'age': 65, 'married': False, 'children': [], 'household': {'region': 'FR'}},
        },
        {
            'name': 'married_J2',
            'income_key': 'wages',
            'case': {'age': 65, 'married': True, 'spouse': {'wages': 0}, 'children': [], 'household': {'region': 'FR'}},
        },
    ],
    'range': [10000, 1000000],
    'edges': [10000, 25000, 50000, 75000, 100000, 125000, 150000, 200000, 750000, 900000],
    'note': 'Fribourg SCC "Autres barèmes dès 2025" (listed under Barèmes actuels for 2026): J1 single & J2 married progressive WHT tables on gross capital benefits.',
}

INPUTS = {
    'montant brut de la prestation en capital': 'wages (CHF)',
    'canton': 'household.region (FR)',
    'situation de famille': 'married (False=J1, True=J2)',
}


def _parse_section(section_text):
    """Parse marginal slice lines from source.txt into [(upper_bound_or_None, rate_decimal), ...]."""
    table = []
    cum = 0
    for line in section_text.splitlines():
        m_first = re.search(r'(\d+,\d{2})\s*%\s+sur les premiers\s+([\d ]+)\s+francs', line)
        if m_first:
            rate = float(m_first.group(1).replace(',', '.')) / 100.0
            width = int(m_first.group(2).replace(' ', ''))
            cum += width
            table.append((cum, rate))
            continue
        m_next = re.search(r'(\d+,\d{2})\s*%\s+sur les\s+([\d ]+)\s+suivants', line)
        if m_next:
            rate = float(m_next.group(1).replace(',', '.')) / 100.0
            width = int(m_next.group(2).replace(' ', ''))
            cum += width
            table.append((cum, rate))
            continue
        m_top = re.search(r'(\d+,\d{2})\s*%\s+sur les montants supérieurs à\s+([\d ]+)', line)
        if m_top:
            rate = float(m_top.group(1).replace(',', '.')) / 100.0
            thresh = int(m_top.group(2).replace(' ', ''))
            if thresh != cum:
                raise ValueError(f'Threshold mismatch in {ID}: expected {cum}, got {thresh}')
            table.append((None, rate))
            continue
    return table


def _load_tables():
    src = os.path.join(F.raw_dir(RAW_ID), 'source.txt')
    text = open(src, encoding='utf-8').read()
    m1 = re.search(r'\bJ1\b(.*?)\bJ2\b', text, re.S)
    m2 = re.search(r'\bJ2\b(.*?)\n\s*I\s+Courtiers', text, re.S)
    if not (m1 and m2):
        raise ValueError(f'Could not locate J1/J2 sections in {src}')
    j1 = _parse_section(m1.group(1))
    j2 = _parse_section(m2.group(1))
    if len(j1) != 9 or len(j2) != 13:
        raise ValueError(f'Unexpected bracket count in {ID}: J1={len(j1)}, J2={len(j2)}')
    return j1, j2


def points():
    j1, j2 = _load_tables()
    pts = []
    for amt in AMOUNTS_J1:
        tax = round(F.brackets(amt, j1), 2)
        case = {'age': 65, 'married': False, 'children': [], 'wages': amt, 'household': {'region': 'FR'}}
        pts.append(F.pt('single_J1', case, amt, {HEAD: tax}, edges=[25000, 50000, 75000, 100000, 125000, 150000, 200000, 750000], note=f'J1 gross={amt}'))
    for amt in AMOUNTS_J2:
        tax = round(F.brackets(amt, j2), 2)
        case = {'age': 65, 'married': True, 'spouse': {'wages': 0}, 'children': [], 'wages': amt, 'household': {'region': 'FR'}}
        pts.append(F.pt('married_J2', case, amt, {HEAD: tax}, edges=[10000, 25000, 50000, 60000, 75000, 100000, 110000, 125000, 150000, 160000, 210000, 900000], note=f'J2 gross={amt}'))
    return F.number(pts)


run = F.runner(RAW_ID, points, raw_name='source.txt')


def snap(x):
    return int(round(x))
