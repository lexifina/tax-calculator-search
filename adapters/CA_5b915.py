"""CRA T4032-ON 2026 federal payroll deduction table, weekly (52pp), Claim Code 0."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ca_t4032_cc0 as T

ID = 'CA_5b915'
URL = 'https://www.canada.ca/content/dam/cra-arc/migration/cra-arc/tx/bsnss/tpcs/pyrll/t4032/2026/t4032-on-52pp-26-eng.pdf'
META, points, run = T.make(ID, 'CA_canada_8895', 52, URL, 'weekly frequency')
INPUTS = {'pay per period (wages / 52)': 'wages', 'payPeriodsPerYear': '52', 'claimCode': '0', 'provinceDec31': 'ON'}


def snap(x):
    return int(round(x))
