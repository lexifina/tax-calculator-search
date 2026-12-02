"""Israel, Bituach Leumi national + health insurance calculator (Simulators/BituahCalculator.aspx): it applies the BTL rates table, so it
carries the same fixed points as IL_flbtlgovil3. Judge IL_flbtlgovil3 patterns once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import IL_flbtlgovil3 as T

ID = 'IL_btl'
URL = 'https://www.btl.gov.il/Simulators/Pages/BituahCalculator.aspx'
RAW_FILE = T.RAW_FILE
META = dict(T.META, id=ID, url=URL, tax='National Insurance and health insurance calculator (BTL), salaried employee', alias_of='IL_flbtlgovil3',
            kind='table', note='alias of IL_flbtlgovil3: same BTL 2026 rates; judge its patterns once')
INPUTS = T.INPUTS
points, run, snap = T.points, T.run, T.snap
