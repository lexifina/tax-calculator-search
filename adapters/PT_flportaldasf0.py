"""Portugal: Autoridade Tributária e Aduaneira — Circular n.º 1/2026 (Tabelas de Retenção na Fonte de IRS 2026 - Continente).
Secondary source (Route 3 — official tables):
https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/legislacao/instrucoes_administrativas/Documents/Circular_1_2026.pdf
Approves Tabelas I–XI (Despacho n.º 233-A/2026, DR 2.ª Série 6 Jan 2026, Art. 99.º-F CIRS, OE 2026 Lei n.º 73-A/2025).
Fixed-point table adapter (40 points across Tabelas I, II, III, and VIII at published bracket limits,
annualized 14x for Portugal's 14 annual salary/pension installments under Art. 99.º-C / 99.º-F CIRS).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "PT_flportaldasf0"
ORIG_URL = "https://www.portaldasfinancas.gov.pt/pt/apoioContribuinte/tabelasRetencao.action"
SOURCE_URL = (
    "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/legislacao/"
    "instrucoes_administrativas/Documents/Circular_1_2026.pdf"
)

FAMILIES = [
    {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    {"name": "single_2c", "income_key": "wages", "case": {"age": 40, "married": False, "children": [8, 11]}},
    {"name": "married_0c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}},
    {"name": "married_2c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 11]}},
    {"name": "pension_single", "income_key": "pension", "case": {"age": 68, "married": False, "children": []}},
]

META = {
    "id": ID,
    "country": "PT",
    "tax": "IRS (Personal Income Tax / PAYE withholding — Circular n.º 1/2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "household",
    "url": ORIG_URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100:incomeTax": "14 * monthly IRS source withholding from Circular 1/2026 Tabelas I/II/III/VIII (floored to integer EUR per Art. 99.º-F(4) CIRS)",
    },
    "families": FAMILIES,
    "secondary_source": {
        "route": 3,
        "url": SOURCE_URL,
        "snapshot": "ce3d9d5b03a3942e082efba45637f6f1a62dc52a5e9a8e48aacd45ddbd7ececf",
        "note": "Official DSIRS Circular n.º 1/2026 (Despacho n.º 233-A/2026, 2026 Mainland IRS withholding tables, Art. 99.º-F CIRS).",
    },
}

INPUTS = {
    "Remuneração mensal R (€) x 14": "wages or pension (EUR/year across 14 statutory installments)",
    "Tabela I / II / III / VIII": "married, spouse.wages, children, age",
}

# Circular n.º 1/2026 (Continente, 1 Jan - 31 Dec 2026)
# (upper_limit, rate, fixed_parcela_or_None, dyn_mult_or_None, dyn_ref_or_None)
TABELA_I_II = [
    (920.00, 0.0000, 0.00, None, None),
    (1042.00, 0.1250, None, 2.60, 1273.85),
    (1108.00, 0.1570, None, 1.35, 1554.83),
    (1154.00, 0.1570, 94.71, None, None),
    (1212.00, 0.2120, 158.18, None, None),
    (1819.00, 0.2410, 193.33, None, None),
    (2119.00, 0.3110, 320.66, None, None),
    (2499.00, 0.3490, 401.19, None, None),
    (3305.00, 0.3836, 487.66, None, None),
    (5547.00, 0.3969, 531.62, None, None),
    (20221.00, 0.4495, 823.40, None, None),
    (float("inf"), 0.4717, 1272.31, None, None),
]

TABELA_III = [
    (991.00, 0.0000, 0.00, None, None),
    (1042.00, 0.1250, None, 2.60, 1372.15),
    (1108.00, 0.1250, None, 1.35, 1677.85),
    (1119.00, 0.1250, 96.17, None, None),
    (1432.00, 0.1272, 98.64, None, None),
    (1962.00, 0.1570, 141.32, None, None),
    (2240.00, 0.1938, 213.53, None, None),
    (2773.00, 0.2277, 289.47, None, None),
    (3389.00, 0.2570, 370.72, None, None),
    (5965.00, 0.2881, 476.12, None, None),
    (20265.00, 0.3843, 1049.96, None, None),
    (float("inf"), 0.4717, 2821.13, None, None),
]

TABELA_VIII = [
    (920.00, 0.0000, 0.00, None, None),
    (1042.00, 0.1250, None, 2.60, 1320.92),
    (1100.00, 0.1570, None, 1.35, 1627.01),
    (1133.00, 0.1570, 111.70, None, None),
    (1239.00, 0.2120, 174.02, None, None),
    (1869.00, 0.2410, 209.96, None, None),
    (2114.00, 0.3110, 340.79, None, None),
    (2361.00, 0.3490, 421.13, None, None),
    (3462.00, 0.4310, 614.74, None, None),
    (5833.00, 0.4460, 666.67, None, None),
    (18332.00, 0.5050, 1010.82, None, None),
    (float("inf"), 0.5300, 1469.12, None, None),
]

SAMPLE_R_WAGES_I_II = [920, 1042, 1154, 1819, 2119, 2499, 3305, 5547]
SAMPLE_R_WAGES_III = [991, 1119, 1432, 1962, 2240, 2773, 3389, 5965]
SAMPLE_R_PENSION_VIII = [920, 1042, 1133, 1239, 1869, 2114, 3462, 5833]


def _monthly_withholding(r_month, brackets, dep_ded, n_deps):
    for lim, rate, fixed_p, dyn_m, dyn_ref in brackets:
        if r_month <= lim:
            if rate == 0.0:
                return 0
            parcela = fixed_p if fixed_p is not None else (rate * dyn_m * (dyn_ref - r_month))
            raw = (r_month * rate) - parcela - (dep_ded * n_deps)
            return max(0, int(math.floor(raw + 1e-9)))
    raise ValueError(f"Out of range: {r_month}")


def points():
    pts = []
    for r in SAMPLE_R_WAGES_I_II:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_I_II, 21.43, 0) * 14
        pts.append(F.pt("single", {"age": 40, "married": False, "children": [], "wages": ann}, ann, {"1100:incomeTax": float(w)}, note=f"Tabela I R={r}"))
    for r in SAMPLE_R_WAGES_I_II:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_I_II, 34.29, 2) * 14
        pts.append(F.pt("single_2c", {"age": 40, "married": False, "children": [8, 11], "wages": ann}, ann, {"1100:incomeTax": float(w)}, note=f"Tabela II R={r}"))
    for r in SAMPLE_R_WAGES_III:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_III, 42.86, 0) * 14
        pts.append(F.pt("married_0c", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [], "wages": ann}, ann, {"1100:incomeTax": float(w)}, note=f"Tabela III R={r}"))
    for r in SAMPLE_R_WAGES_III:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_III, 42.86, 2) * 14
        pts.append(F.pt("married_2c", {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 11], "wages": ann}, ann, {"1100:incomeTax": float(w)}, note=f"Tabela III R={r}"))
    for r in SAMPLE_R_PENSION_VIII:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_VIII, 0.0, 0) * 14
        pts.append(F.pt("pension_single", {"age": 68, "married": False, "children": [], "pension": ann}, ann, {"1100:incomeTax": float(w)}, note=f"Tabela VIII R={r}"))
    return F.number(pts)


run = F.runner(ID, points, raw_name="circular_1_2026.txt")
