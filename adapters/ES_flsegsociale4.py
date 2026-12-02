"""Spain: Seguridad Social Cotización de Trabajadores (Régimen General 2026).
Source page: https://www.seg-social.es/wps/portal/wss/internet/Trabajadores/CotizacionRecaudacionTrabajadores/36537
Document: raw/ES_flsegsociale4/page.html
Fixed-point table adapter:
  Contribution bases (Bases de cotización contingencias comunes 2026, Grupos 4-7 / general monthly):
    Base mínima: 1,424.40 EUR/month (17,092.80 EUR/year)
    Base máxima: 5,101.20 EUR/month (61,214.40 EUR/year)
  Contribution rates:
    Employee (2100):
      Contingencias Comunes: 4.70%
      Desempleo (general): 1.55%
      Formación Profesional: 0.10%
      Mecanismo de Equidad Intergeneracional (MEI): 0.15%
      Total: 6.50%
    Employer (2200):
      Contingencias Comunes: 23.60%
      Desempleo (general): 5.50%
      FOGASA: 0.20%
      Formación Profesional: 0.60%
      MEI: 0.75%
      Total: 30.65%
  Cotización adicional de solidaridad (LGSS art. 19 bis / DT 42ª; Orden PJC/297/2026 art. 17):
    Band 1 (base_max to +10%, 5,101.20 to 5,611.32 EUR/mo): EE 0.19%, ER 0.96%
    Band 2 (+10% to +50%, 5,611.32 to 7,651.80 EUR/mo): EE 0.21%, ER 1.04%
    Band 3 (>+50%, >7,651.80 EUR/mo): EE 0.24%, ER 1.22%
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "ES_flsegsociale4"
PAGE_URL = "https://www.seg-social.es/wps/portal/wss/internet/Trabajadores/CotizacionRecaudacionTrabajadores/36537"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
HTML_PATH = os.path.join(RAW_DIR, "page.html")

META = {
    "id": ID,
    "country": "ES",
    "tax": "Seguridad Social Cotización Régimen General 2026",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "EUR",
    "headings": {
        "2100": "Employee social security contribution (Contingencias Comunes 4.70% + Desempleo 1.55% + FP 0.10% + MEI 0.15% = 6.50%)",
        "2200": "Employer social security contribution (Contingencias Comunes 23.60% + Desempleo 5.50% + FOGASA 0.20% + FP 0.60% + MEI 0.75% = 30.65%)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [17093, 61214],
    "step": 1000,
    "points": True,
    "note": "Official Seguridad Social 2026 contribution bases and rates for Régimen General.",
}

INPUTS = {
    "wages": "annual gross wages -> monthly base (bounded by min 1,424.40 and max 5,101.20) * 12 + LGSS art. 19 bis solidarity bands",
    "adult.esFullYearFullTime": "True (full-year full-time employee, applying 12-month minimum base 17,092.80 EUR)",
}

SAMPLE_WAGES = [
    12000,
    14000,
    16000,
    17092.80,
    18000,
    20000,
    22000,
    25000,
    28000,
    30000,
    35000,
    40000,
    45000,
    50000,
    55000,
    60000,
    61214.40,
    65000,
    70000,
    75000,
    80000,
    90000,
    100000,
]

MIN_MONTHLY = 1424.40
MAX_MONTHLY = 5101.20
SOL_B1_MAX = 5611.32   # +10% above base maxima
SOL_B2_MAX = 7651.80   # +50% above base maxima
RATE_EE = 0.0650
RATE_ER = 0.3065
SOL_EE = (0.0019, 0.0021, 0.0024)
SOL_ER = (0.0096, 0.0104, 0.0122)


def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            "family": "employee",
            "case": {"wages": w, "age": 40, "married": False, "children": [], "adult": {"esFullYearFullTime": True}},
            "amount": w,
            "edges": [],
        })
    return pts


def run(case):
    wages = float(case.get("wages", 0))
    raw_rel = os.path.relpath(HTML_PATH, os.path.dirname(RAW_DIR)) if os.path.exists(HTML_PATH) else ""
    if wages <= 0:
        return {"outputs": {"2100": 0, "2200": 0}, "raw_file": raw_rel}

    monthly = wages / 12.0
    monthly_base = max(MIN_MONTHLY, min(MAX_MONTHLY, monthly))
    annual_base = monthly_base * 12.0

    b1 = max(0.0, min(monthly, SOL_B1_MAX) - MAX_MONTHLY) * 12.0
    b2 = max(0.0, min(monthly, SOL_B2_MAX) - SOL_B1_MAX) * 12.0
    b3 = max(0.0, monthly - SOL_B2_MAX) * 12.0

    emp_due = annual_base * RATE_EE + b1 * SOL_EE[0] + b2 * SOL_EE[1] + b3 * SOL_EE[2]
    er_due = annual_base * RATE_ER + b1 * SOL_ER[0] + b2 * SOL_ER[1] + b3 * SOL_ER[2]

    return {
        "outputs": {
            "2100": int(round(emp_due)),
            "2200": int(round(er_due)),
        },
        "raw_file": raw_rel,
    }


def snap(x):
    return int(round(x / 1000.0)) * 1000
