"""CRA T4032-ON 2026 federal payroll deduction table, biweekly (26pp), Claim Code 0."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ca_t4032_cc0 as T

ID = 'CA_42bac'
URL = 'https://www.canada.ca/content/dam/cra-arc/migration/cra-arc/tx/bsnss/tpcs/pyrll/t4032/2026/t4032-on-26pp-26-eng.pdf'
META, points, run = T.make(ID, 'CA_canada_bf93', 26, URL, 'biweekly frequency')
INPUTS = {'pay per period (wages / 26)': 'wages', 'payPeriodsPerYear': '26', 'claimCode': '0', 'provinceDec31': 'ON'}


def snap(x):
    return int(round(x))
