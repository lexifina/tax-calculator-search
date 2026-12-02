"""India e-Filing portal Tax Calculator (eportal.incometax.gov.in #/TaxCalc/calculator): the same tool whose user page is IN_itcalc
(www.incometax.gov.in/iec/foportal/income-tax-calculator, "Tax Calculator service ... calculate tax"). Alias of IN_itcalc with the same fixed points
from the Budget 2025-26 speech annex (29 Nov 2026). Judge IN_itcalc patterns once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import IN_itcalc as T

ID = 'IN_fleportalinc0'
URL = 'https://eportal.incometax.gov.in/iec/foservices/#/TaxCalc/calculator'
RAW_FILE = T.RAW_FILE
META = dict(T.META, id=ID, url=URL, tax='income tax (e-Filing portal Tax Calculator, AY 2026-27 new regime)', alias_of='IN_itcalc',
            note='alias of IN_itcalc: same calculator; judge IN_itcalc patterns once')
INPUTS = T.INPUTS
points, run, snap = T.points, T.run, T.snap
