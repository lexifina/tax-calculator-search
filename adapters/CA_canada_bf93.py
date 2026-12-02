"""CRA T4032-ON 2026 payroll deduction tables, biweekly (26 pays a year): federal + Ontario tax at claim code 1 as fixed points
(29 Nov 2026). See _ca_t4032_alt.py and alt/ALT.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ca_t4032_alt as T

ID = 'CA_canada_bf93'
URL = 'https://www.canada.ca/content/dam/cra-arc/migration/cra-arc/tx/bsnss/tpcs/pyrll/t4032/2026/t4032-on-26pp-26-eng.pdf'
META, points, run = T.make(ID, 26, URL, 'biweekly frequency')
INPUTS = {'pay per period (wages / 26)': 'wages', 'claim code': '1 (basic personal amounts)', 'province': 'Ontario (model default)'}


def snap(x):
    return int(round(x))
