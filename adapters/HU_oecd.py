"""Hungary: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
ID = 'HU_oecd'
META, INPUTS, points, run, snap = _oecd.make('HU', 'HUN', 'HUF', 2025)
