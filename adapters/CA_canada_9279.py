"""CRA T4032-QC 2026 federal payroll deductions table, semi-monthly (24 pays a year): federal tax at claim code 1 as fixed points, compared with
the model's federal incomeTax head (30 Nov 2026).
See _ca_t4032_alt.make_qc and alt/ALT.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ca_t4032_alt as T

ID = 'CA_canada_9279'
URL = 'https://www.canada.ca/content/dam/cra-arc/migration/cra-arc/tx/bsnss/tpcs/pyrll/t4032/2026/t4032-qc-24pp-26-eng.pdf'
META, points, run = T.make_qc(ID, 24, URL, 'semi-monthly frequency')
INPUTS = {'pay per period (wages / 24)': 'wages', 'claim code': '1 (basic personal amount)', 'province': 'provinceDec31 QC'}


def snap(x):
    return int(round(x))
