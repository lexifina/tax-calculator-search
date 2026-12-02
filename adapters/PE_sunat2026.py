"""Peru: SUNAT 'Calculo del impuesto' (fifth-category income tax on employment, orientacion.sunat.gob.pe) with the 2026 UIT from SUNAT's
UIT table (S/ 5,500, D.S. N 301-2025-EF).
URLs: https://orientacion.sunat.gob.pe/3071-02-calculo-del-impuesto and https://www.sunat.gob.pe/indicestasas/uit.html
Fixed-point adapter (op_manual, 30 Nov 2026). Sources saved once: raw/PE_sunat2026/page.html, page.txt,
calc_impuesto_anual.png (the page's rate box), uit.html, uit.txt.
Opened while re-triaging the URL-less manual row PE_0d2f9 (pit_5th_category_withholding); its URL twin PE_sunat (login) carried a 2022 example.
Printed rules used: step 2, deduct a fixed 7 UIT from the gross annual remuneration (no withholding when it does not exceed 7 UIT);
step 3, rates on the net annual remuneration: up to 5 UIT 8 %, over 5 to 20 UIT 14 %, over 20 to 35 UIT 17 %, over 35 to 45 UIT 20 %,
over 45 UIT 30 % (image calc_impuesto_anual.png); the additional 3 UIT deduction is applied only in the annual return (needs expenses: not used).
Annual projected tax = the year's tax on a full year of equal pay."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PE_sunat2026'
UIT = 5_500
META = {'id': ID, 'country': 'PE', 'tax': 'Income tax on employment income (renta de quinta categoria), SUNAT calculation with the 2026 UIT',
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'PEN',
        'url': 'https://orientacion.sunat.gob.pe/3071-02-calculo-del-impuesto',
        'headings': {'1100': 'annual fifth-category income tax: (gross annual pay - 7 UIT) on the 8/14/17/20/30 % scale, UIT 5,500'},
        'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
        'extra_inputs': {'deductible_expenses': 'additional deduction up to 3 UIT for listed expenses (annual return only)'},
        'note': 'Gross annual remuneration = wages (12 salaries + 2 gratificaciones, as SUNAT counts it). UIT 2026 = S/ 5,500 (sunat.gob.pe UIT table, D.S. 301-2025-EF).'}
INPUTS = {'remuneracion bruta anual': 'wages'}
SCALE = [(5 * UIT, 0.08), (20 * UIT, 0.14), (35 * UIT, 0.17), (45 * UIT, 0.20), (None, 0.30)]
EDGES = [7 * UIT + b for b, _ in SCALE if b] + [7 * UIT]
WAGES = [30_000, 38_500, 40_000, 60_000, 66_000, 80_000, 100_000, 148_500, 150_000, 200_000, 231_000, 250_000, 286_000, 300_000, 500_000]


def points():
    out = [F.pt('employee', {'wages': w, 'age': 40}, w, {'1100': F.brackets(max(0, w - 7 * UIT), SCALE)}, EDGES) for w in WAGES]
    return F.number(out)


run = F.runner(ID, points, raw_name='page.txt')


def snap(x):
    return int(round(x))
