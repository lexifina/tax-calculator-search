"""Guyana Revenue Authority (GRA) Personal Income Tax Calculator (old URL): alias of GY_graincometax (2026)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import GY_graincometax as T

ID = "GY_graincometax2"
URL = "https://gra.gov.gy/quick-links/calculators/income-tax-calculator/"
META = dict(
    T.META,
    id=ID,
    url=URL,
    alias_of="GY_graincometax",
    note="al2 alias of GY_graincometax: obsolete GRA PIT calculator URL superseded by GY_graincometax",
)
INPUTS = T.INPUTS
run, snap = T.run, T.snap
