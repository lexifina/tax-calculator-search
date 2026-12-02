"""IRS Withholding Calculator (old URL): it now redirects to the IRS Tax Withholding Estimator, so it is the same tool as US_twe and carries the same fixed points (alias).
Its patterns are US_twe's patterns: judge them once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import US_twe as T

ID = 'US_irsirswithho'
URL = 'https://www.irs.gov/individuals/irs-withholding-calculator'
RAW_FILE = T.RAW_FILE
META = dict(T.META, id=ID, url=URL, tax='withholding tax (IRS Withholding Calculator, now the Tax Withholding Estimator)', alias_of='US_twe',
            note='alias of US_twe: the old URL redirects to the Tax Withholding Estimator; judge US_twe patterns once')
INPUTS = T.INPUTS
points, run, snap = T.points, T.run, T.snap
