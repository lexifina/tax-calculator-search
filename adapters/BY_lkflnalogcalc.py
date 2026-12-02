"""Belarus MNS Personal Income Tax Calculator (Подоходный налог).
Portal: https://lkfl.portal.nalog.gov.by/web/guest/nalog-calc
Alias of BY_nalog (same tool at alternative portal path).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BY_nalog as T

ID = 'BY_lkflnalogcalc'
URL = 'https://lkfl.portal.nalog.gov.by/web/guest/nalog-calc'
META = dict(T.META, id=ID, url=URL, alias_of='BY_nalog',
            note='Alias of BY_nalog: same MNS portal calculator under /web/guest/nalog-calc path.')
INPUTS = T.INPUTS
snap = T.snap
run = T.run
