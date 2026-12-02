"""Official Dutch payroll withholding specification (Belastingdienst, 2025).
Duplicate row NL_belastingdienst_85e4x mapping to Belastingdienst Rekenvoorschriften 2025.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import NL_belastingdienst_85e4 as base

ID = "NL_belastingdienst_85e4x"
URL = base.URL
RAW_FILE = base.RAW_FILE

META = dict(base.META)
META["id"] = ID

INPUTS = base.INPUTS
points = base.points
snap = base.snap

def run(case):
    res = base.run(case)
    return res
