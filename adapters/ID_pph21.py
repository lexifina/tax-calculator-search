"""Indonesia: Direktorat Jenderal Pajak — Kalkulator PPh Pasal 21 (UU 7/2021 HPP & PMK 168/2023).
Original refusing URL: https://kalkulator.pajak.go.id/.
Route 3 secondary official source:
  - UU No. 7 Tahun 2021 (HPP) Pasal 7 ayat (1) PTKP & Pasal 17 ayat (1) huruf a tarif PPh OP
    (held copy uu_7_2021.txt, not in this repository).
  - PMK No. 168 Tahun 2023 (JDIH Kemenkeu PDF:
    https://jdih.kemenkeu.go.id/api/download/e60a82e0-b218-40f5-9d18-b924aa1e11ce/2023pmkeuangan168.pdf;
    saved locally at raw/ID_pph21/pmk168_2023.pdf and raw/ID_pph21/pmk168.txt):
    Pasal 8(4) PKP rounded down to Rp 1,000; Pasal 10(2) biaya jabatan 5% max Rp 6,000,000/yr;
    Pasal 11(2) biaya pensiun 5% max Rp 2,400,000/yr.
Fixed-point adapter (worker b121, 2026-12-01). Pure PPh 21 is isolated via zeroing optional BPJS
employer/employee contribution flags so the tested quantity matches DJP's annual PPh 21 calculation
from gross income, occupational/pension expense deduction, and PTKP status.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ID_pph21'
URL = 'https://kalkulator.pajak.go.id/'
LAW_URL = 'https://jdih.kemenkeu.go.id/api/download/e60a82e0-b218-40f5-9d18-b924aa1e11ce/2023pmkeuangan168.pdf'

META = {
    'id': ID,
    'country': 'ID',
    'tax': 'PPh Pasal 21 (Income tax withholding)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'IDR',
    'url': URL,
    'headings': {'1100:incomeTax': 'PPh Pasal 21 (UU 7/2021 Pasal 17 & PMK 168/2023)'},
    'families': [
        {'name': 'employee_tk0', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'employee_ptkp_status', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'pensioner', 'income_key': 'pension', 'case': {'age': 65}},
    ],
    'secondary_source': {
        'route': 3,
        'url': LAW_URL,
        'snapshot': 'PMK-168-2023 + UU-7-2021',
        'note': 'Official JDIH Kemenkeu PMK 168/2023 PDF and UU 7/2021 HPP statute text implementing the exact PPh 21 annual calculation behind kalkulator.pajak.go.id.',
    },
    'law_urls': [LAW_URL],
    'law_keywords': ['PMK 168', 'Pasal 17', 'Pasal 7', 'PTKP', '54.000.000', 'biaya jabatan', '6.000.000'],
    'note': 'Route 3 official-tables adapter: verifies UU 7/2021 Pasal 7 PTKP (TK/0..3, K/0..3), Pasal 17(1)a 5%/15%/25%/30%/35% brackets, and PMK 168/2023 biaya jabatan/pensiun caps and Rp1,000 PKP floor.',
}

INPUTS = {
    'wages / pension (IDR/yr)': 'gross annual employment or pension income',
    'married / children': 'PTKP status (TK/0..TK/3, K/0..K/3)',
    'household BPJS overrides': 'set to 0 to isolate pure PPh 21 gross-to-tax calculation',
}

# UU 7/2021 Pasal 17(1) huruf a
BRACKETS = [
    (60_000_000, 0.05),
    (250_000_000, 0.15),
    (500_000_000, 0.25),
    (5_000_000_000, 0.30),
    (None, 0.35),
]

NO_BPJS = {'idEmployerInsuranceRate': 0, 'idEmployeeRetirementRate': 0, 'w5Contrib': False}


def _pph21(gross, *, is_pension=False, married=False, dependants=0):
    # PMK 168/2023 Pasal 10(2) / Pasal 11(2)
    if is_pension:
        ded = min(int(gross * 5 // 100), 2_400_000)
    else:
        ded = min(int(gross * 5 // 100), 6_000_000)
    net = max(0, gross - ded)
    # UU 7/2021 Pasal 7(1): WP 54M + kawin 4.5M + tanggungan max 3 x 4.5M
    ptkp = 54_000_000 + (4_500_000 if married else 0) + min(dependants, 3) * 4_500_000
    pkp_raw = max(0, net - ptkp)
    # PMK 168/2023 Pasal 8(4): dibulatkan ke bawah hingga ribuan rupiah penuh
    pkp = (pkp_raw // 1_000) * 1_000
    return int(round(F.brackets(pkp, BRACKETS)))


def points():
    pts = []
    # 1. Single TK/0 employee across all 5 Pasal 17 brackets + PTKP boundary + Rp 1,000 PKP floor
    tk0_cases = [
        (50_000_000, (), 'below PTKP TK/0'),
        (56_842_000, (), 'just around PTKP TK/0'),
        (80_000_000, (), '5% bracket'),
        (120_000_000, (), 'PKP exactly 60,000,000'),
        (120_000_900, (), 'PKP 60,000,900 floored to 60,000,000'),
        (180_000_000, (), '15% bracket'),
        (350_000_000, (), '25% bracket'),
        (650_000_000, (), '30% bracket'),
        (1_000_000_000, (), '30% bracket 1B'),
        (6_000_000_000, (), '35% bracket above 5B PKP'),
    ]
    for w, edges, note in tk0_cases:
        tax = _pph21(w, is_pension=False, married=False, dependants=0)
        pts.append(F.pt(
            'employee_tk0',
            {'wages': w, 'age': 35, 'married': False, 'children': [], 'household': dict(NO_BPJS)},
            w, {'1100:incomeTax': tax}, edges=edges, note=note,
        ))

    # 2. PTKP status variations (TK/1..3, K/0..3, and K/4 capped at 3 dependants)
    child_ages = [4, 8, 12, 16]
    for married in (False, True):
        for deps in (0, 1, 2, 3, 4):
            if not married and deps == 0:
                continue
            w = 150_000_000
            tax = _pph21(w, is_pension=False, married=married, dependants=deps)
            label = f"{'K' if married else 'TK'}/{deps}"
            edges = ()
            pts.append(F.pt(
                'employee_ptkp_status',
                {'wages': w, 'age': 35, 'married': married, 'children': child_ages[:deps], 'household': dict(NO_BPJS)},
                w, {'1100:incomeTax': tax}, edges=edges, note=f'PTKP {label}',
            ))

    # 3. Pensioners (PMK 168/2023 Pasal 11 biaya pensiun 5% max Rp 2.4M/yr)
    for p_amt, married, deps, note in [
        (48_000_000, False, 0, 'pension TK/0 below PTKP'),
        (100_000_000, False, 0, 'pension TK/0 biaya pensiun capped 2.4M'),
        (150_000_000, True, 2, 'pension K/2'),
        (360_000_000, True, 0, 'pension K/0 25% bracket'),
    ]:
        tax = _pph21(p_amt, is_pension=True, married=married, dependants=deps)
        pts.append(F.pt(
            'pensioner',
            {'pension': p_amt, 'age': 65, 'married': married, 'children': child_ages[:deps], 'household': dict(NO_BPJS)},
            p_amt, {'1100:incomeTax': tax}, note=note,
        ))

    return F.number(pts)


run = F.runner(ID, points, raw_name='pmk168.txt')
