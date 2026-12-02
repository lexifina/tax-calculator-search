"""ATO Simple tax calculator (second registry URL of the same tool): alias of AU_simple with the same fixed points (30 Nov 2026).
Judge AU_simple patterns once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import AU_simple as T

ID = 'AU_flatogovau1'
URL = 'https://www.ato.gov.au/calculators-and-tools/simple-tax-calculator'
RAW_FILE = T.RAW_FILE
META = dict(T.META, id=ID, url=URL, tax='ATO simple tax calculator (as AU_simple)', tax_year='2025-26', alias_of='AU_simple',
            note='alias of AU_simple: same ATO calculator; judge AU_simple patterns once')
INPUTS = T.INPUTS
points, run, snap = T.points, T.run, T.snap
