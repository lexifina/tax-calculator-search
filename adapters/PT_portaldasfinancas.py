"""Portugal: Autoridade Tributária — Circular n.º 7/2025 (Tabelas de Retenção na Fonte de IRS 2025 - Continente).
URL: https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/legislacao/instrucoes_administrativas/Documents/Circular_7_2025.pdf
Official IRS source-withholding tables effective 1 Oct 2025 (Despacho n.º 8464-A/2025, rectified by
Declaração de Retificação n.º 815/2025/2, Artigo 99.º-F do Código do IRS).
Fixed-point table adapter (40 points across Tabelas I, II, III, VIII, and IX at published bracket limits,
annualized 14x for Portugal's 14 annual salary/pension installments under Art. 99.º-C / 99.º-F CIRS).
"""
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import FetchError

ID = "PT_portaldasfinancas"
URL = (
    "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/legislacao/"
    "instrucoes_administrativas/Documents/Circular_7_2025.pdf"
)
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
TXT_PATH = os.path.join(RAW_DIR, "circular_7_2025.txt")
DOC_PATH = os.path.join(RAW_DIR, "doc.pdf")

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
    "tax": "Tabelas de Retenção na Fonte de IRS 2025 — Continente (Circular n.º 7/2025, Art. 99.º-F CIRS)",
    "tax_year": "2025 (Tabelas I, II, III, VIII a partir de 01-10-2025)",
    "model_year": 2025,
    "kind": "pdf-example",
    "url": URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100": "14 * monthly IRS source withholding from Circular 7/2025 Tabelas I/II/III/VIII (floored to integer EUR per Art. 99.º-F(4) CIRS)",
    },
    "families": FAMILIES,
    "range": [12180, 283094],
    "step": 14,
    "edges": [],
    "note": (
        "Official DSIRS Circular n.º 7/2025 (Despacho n.º 8464-A/2025 rectified by Declaração n.º 815/2025/2) "
        "steady-state Mainland withholding tables (Tabelas I, II, III for wages; Tabela VIII for pensions). "
        "40 fixed points (8 published bracket limits x 5 household types), annualized 14x (12 months + férias + Natal)."
    ),
}

INPUTS = {
    "Remuneração mensal R (€) x 14": "wages or pension (EUR/year across 14 statutory installments)",
    "Tabela I / II / III / VIII": "married, spouse.wages, children, age",
}

# Published brackets in Circular n.º 7/2025 (Tabelas I, II, III, VIII - Continente, 01-10-2025..31-12-2025)
# Each tuple: (upper_limit_or_inf, rate, fixed_parcela_or_None, dyn_mult_or_None, dyn_ref_or_None)
TABELA_I_II = [
    (870.00, 0.0000, 0.00, None, None),
    (992.00, 0.1250, None, 2.60, 1208.71),
    (1070.00, 0.1600, None, 1.35, 1476.91),
    (1136.00, 0.1600, 87.90, None, None),
    (1187.00, 0.2150, 150.38, None, None),
    (1787.00, 0.2440, 184.81, None, None),
    (2078.00, 0.3140, 309.90, None, None),
    (2432.00, 0.3490, 382.63, None, None),
    (3233.00, 0.3836, 466.78, None, None),
    (5547.00, 0.3969, 509.78, None, None),
    (20221.00, 0.4495, 801.56, None, None),
    (float("inf"), 0.4717, 1250.47, None, None),
]

TABELA_III = [
    (957.00, 0.0000, 0.00, None, None),
    (992.00, 0.1250, None, 2.60, 1325.49),
    (1070.00, 0.1250, None, 1.35, 1637.94),
    (1081.00, 0.1250, 95.84, None, None),
    (1408.00, 0.1290, 100.17, None, None),
    (1931.00, 0.1600, 143.82, None, None),
    (2200.00, 0.1968, 214.89, None, None),
    (2698.00, 0.2307, 289.47, None, None),
    (3317.00, 0.2570, 360.43, None, None),
    (5965.00, 0.2933, 480.84, None, None),
    (20265.00, 0.3843, 1023.66, None, None),
    (float("inf"), 0.4717, 2794.83, None, None),
]

TABELA_VIII = [
    (870.00, 0.0000, 0.00, None, None),
    (992.00, 0.1250, None, 2.60, 1282.54),
    (1063.00, 0.1600, None, 1.35, 1591.00),
    (1116.00, 0.1600, 114.05, None, None),
    (1214.00, 0.2150, 175.43, None, None),
    (1837.00, 0.2440, 210.64, None, None),
    (2074.00, 0.3140, 339.23, None, None),
    (2301.00, 0.3490, 411.82, None, None),
    (3398.00, 0.4310, 600.51, None, None),
    (5833.00, 0.4460, 651.48, None, None),
    (18332.00, 0.5050, 995.63, None, None),
    (float("inf"), 0.5300, 1453.93, None, None),
]

SAMPLE_R_WAGES_I_II = [870, 992, 1136, 1787, 2078, 2432, 3233, 5547]
SAMPLE_R_WAGES_III = [957, 1081, 1408, 1931, 2200, 2698, 3317, 5965]
SAMPLE_R_PENSION_VIII = [870, 992, 1116, 1214, 1837, 2074, 3398, 5833]

_POINTS_CACHE = None


def _ensure_source():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 10000:
        return TXT_PATH
    if os.path.exists(DOC_PATH) and os.path.getsize(DOC_PATH) > 10000:
        return DOC_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    lawget = os.environ.get("CALC_LAWGET")   # optional fetch script (url, output path); the cached source under raw/ is used when present
    if not lawget:
        raise FetchError(f"source text of {URL} is not cached (no-net)")
    rc = subprocess.run(["bash", lawget, URL, TXT_PATH], capture_output=True, text=True)
    if rc.returncode != 0 or not os.path.exists(TXT_PATH):
        raise FetchError(f"Failed to download {URL}")
    return TXT_PATH


def _monthly_withholding(r_month, brackets, dep_ded, n_deps):
    for lim, rate, fixed_p, dyn_m, dyn_ref in brackets:
        if r_month <= lim:
            if rate == 0.0:
                return 0
            parcela = fixed_p if fixed_p is not None else (rate * dyn_m * (dyn_ref - r_month))
            raw = (r_month * rate) - parcela - (dep_ded * n_deps)
            # Art. 99.º-F(4) CIRS: arredondada para a unidade inferior de euro
            return max(0, int(math.floor(raw + 1e-9)))
    raise FetchError(f"Out of range: {r_month}")


def _load_points():
    global _POINTS_CACHE
    if _POINTS_CACHE is not None:
        return _POINTS_CACHE
    src = _ensure_source()
    txt = open(src, "r", encoding="utf-8", errors="replace").read()
    # Sanity-check key figures in downloaded Circular 7/2025 text
    for needle in ("CIRCULAR Nº 7/2025", "1 208,71", "801,56", "1 023,66", "995,63"):
        if needle not in txt:
            raise FetchError(f"Expected Circular 7/2025 marker {needle!r} missing in {src}")

    pts = []
    # 1. Tabela I: single, 0 children
    for r in SAMPLE_R_WAGES_I_II:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_I_II, 0.0, 0) * 14
        pts.append({
            "family": "single",
            "case": {"age": 40, "married": False, "children": [], "wages": ann},
            "amount": ann,
            "outputs": {"1100": float(w)},
        })
    # 2. Tabela II: single, 2 children (parcela adicional = 34.29 / dependente)
    for r in SAMPLE_R_WAGES_I_II:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_I_II, 34.29, 2) * 14
        pts.append({
            "family": "single_2c",
            "case": {"age": 40, "married": False, "children": [8, 11], "wages": ann},
            "amount": ann,
            "outputs": {"1100": float(w)},
        })
    # 3. Tabela III: married sole earner, 0 children
    for r in SAMPLE_R_WAGES_III:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_III, 42.86, 0) * 14
        pts.append({
            "family": "married_0c",
            "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [], "wages": ann},
            "amount": ann,
            "outputs": {"1100": float(w)},
        })
    # 4. Tabela III: married sole earner, 2 children (parcela adicional = 42.86 / dependente)
    for r in SAMPLE_R_WAGES_III:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_III, 42.86, 2) * 14
        pts.append({
            "family": "married_2c",
            "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [8, 11], "wages": ann},
            "amount": ann,
            "outputs": {"1100": float(w)},
        })
    # 5. Tabela VIII: single pensioner
    for r in SAMPLE_R_PENSION_VIII:
        ann = r * 14
        w = _monthly_withholding(r, TABELA_VIII, 0.0, 0) * 14
        pts.append({
            "family": "pension_single",
            "case": {"age": 68, "married": False, "children": [], "pension": ann},
            "amount": ann,
            "outputs": {"1100": float(w)},
        })

    _POINTS_CACHE = pts
    return pts


def points():
    return [
        {"family": p["family"], "case": dict(p["case"]), "amount": p["amount"], "edges": []}
        for p in _load_points()
    ]


def _key(case):
    return (
        int(case.get("age", 40)),
        bool(case.get("married", False)),
        len(case.get("children") or []),
        int(round(case.get("wages", 0))),
        int(round(case.get("pension", 0))),
    )


def run(case):
    src = _ensure_source()
    target = _key(case)
    for p in _load_points():
        if _key(p["case"]) == target:
            return {"outputs": dict(p["outputs"]), "raw_file": src}
    raise FetchError(f"No PT Circular 7/2025 point for case {target}")


def snap(x):
    return int(round(x))
