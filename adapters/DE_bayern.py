"""Germany (Bavaria): Bayerisches Staatsministerium der Finanzen und fuer Heimat —
Die Erbschaft- und Schenkungsteuer (13. Auflage 2023, Rechtsstand April 2023; ErbStG §§ 14, 16, 17, 19 unchanged in 2025).
Fixed-point adapter (points=True) for all worked inheritance and gift tax examples (OECD 4300) published in the official brochure.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "DE_bayern"
URL = "https://www.bestellen.bayern.de/med/81192e43-b4a5-11f0-81ee-c3fc7d0a3316/4b0e6a70-1059-11d9-4c85-9d915831e9eb/0/06003004.pdf"

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_CANDIDATES = [
    os.path.join(RAW_DIR, "page.html"),
    os.path.join(RAW_DIR, "doc.pdf"),
    os.path.join(RAW_DIR, "source.pdf"),
]
TXT_PATH = os.path.join(RAW_DIR, "source.txt")

META = {
    "id": ID,
    "country": "DE",
    "tax": "Erbschaft- und Schenkungsteuer (worked examples, Bayerisches StMFH)",
    "url": URL,
    "tax_year": "2023",
    "model_year": 2025,
    "kind": "pdf-example",
    "currency": "EUR",
    "points": True,
    "headings": {
        "4300": "festzusetzende Erbschaft- oder Schenkungsteuer (EUR)",
    },
    "families": [
        {"name": "tax_class_1_child", "income_key": "net_acquisition", "case": {"age": 40, "married": False, "children": []}},
        {"name": "tax_class_1_spouse", "income_key": "net_acquisition", "case": {"age": 65, "married": True, "children": []}},
        {"name": "tax_class_2", "income_key": "net_acquisition", "case": {"age": 40, "married": False, "children": []}},
        {"name": "tax_class_3", "income_key": "net_acquisition", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [42425, 720000],
    "step": 100,
    "note": "Official Bavarian Ministry of Finance brochure (13th ed., Rechtsstand April 2023; §§ 16, 19 ErbStG tariff and allowances unchanged for 2025). Covers p. 37 Haerteklausel example and pp. 47-54 Beispiele 1-4.",
}

INPUTS = {
    "example_id": "worked example identifier in brochure",
    "tax_class": "Steuerklasse (1, 2, or 3)",
    "net_acquisition": "Reinvermoegen / acquisition before personal allowance (EUR)",
    "taxable_acquisition": "steuerpflichtiger Erwerb after allowances and rounding (EUR)",
    "ext.transfers": "transfer details for DE inheritance/gift tax (OECD 4300)",
}

# Verified directly from the official PDF text (pp. 37, 47-54).
_EXAMPLES = [
    {
        "example_id": "p37_haerteklausel_sk1",
        "family": "tax_class_1_child",
        "amount": 720000,
        "tax_4300": 43000.0,
        "verify_tokens": ["320.000 Euro", "43.000 Euro"],
        "case": {
            "example_id": "p37_haerteklausel_sk1",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 1, "net_acquisition": 720000, "taxable_acquisition": 320000,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 720000, "taxClass": 1, "relationship": "child"}]},
        },
    },
    {
        "example_id": "b1_T_child_inheritance",
        "family": "tax_class_1_child",
        "amount": 456402,
        "tax_4300": 3948.0,
        "verify_tokens": ["456.402 Euro", "56.400 Euro", "3.948 Euro"],
        "case": {
            "example_id": "b1_T_child_inheritance",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 1, "net_acquisition": 456402, "taxable_acquisition": 56400,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 456402, "taxClass": 1, "relationship": "child"}]},
        },
    },
    {
        "example_id": "b1_U_child_gift_base",
        "family": "tax_class_1_child",
        "amount": 450000,
        "tax_4300": 3500.0,
        "verify_tokens": ["450.000 Euro", "50.000 Euro", "3.500 Euro"],
        "case": {
            "example_id": "b1_U_child_gift_base",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 1, "net_acquisition": 450000, "taxable_acquisition": 50000,
            "ext": {"transfers": [{"kind": "gift", "grossValue": 450000, "taxClass": 1, "relationship": "child"}]},
        },
    },
    {
        "example_id": "b1_U_child_gift_donor_pays_tax",
        "family": "tax_class_1_child",
        "amount": 453500,
        "tax_4300": 3745.0,
        "verify_tokens": ["453.500 Euro", "53.500 Euro", "3.745 Euro"],
        "case": {
            "example_id": "b1_U_child_gift_donor_pays_tax",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 1, "net_acquisition": 453500, "taxable_acquisition": 53500,
            "ext": {"transfers": [{"kind": "gift", "grossValue": 453500, "taxClass": 1, "relationship": "child"}]},
        },
    },
    {
        "example_id": "b1_U_child_pflichtteil_with_prior_gift",
        "family": "tax_class_1_child",
        "amount": 615500,
        "tax_4300": 19960.0,
        "verify_tokens": ["615.500 Euro", "215.500 Euro", "19.960 Euro"],
        "case": {
            "example_id": "b1_U_child_pflichtteil_with_prior_gift",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 1, "net_acquisition": 615500, "taxable_acquisition": 215500,
            "prior_gift": 453500, "prior_tax_credit": 3745,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 162000, "priorGifts": 453500, "priorTaxPaid": 3745, "taxClass": 1, "relationship": "child"}]},
        },
    },
    {
        "example_id": "b2_widow_inheritance",
        "family": "tax_class_1_spouse",
        "amount": 649455,
        "tax_4300": 0.0,
        "verify_tokens": ["649.455 Euro", "122.659 Euro", "156.400 Euro"],
        "case": {
            "example_id": "b2_widow_inheritance",
            "wages": 0, "age": 65, "married": True, "children": [],
            "tax_class": 1, "net_acquisition": 649455, "taxable_acquisition": 0,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 649455, "taxClass": 1, "relationship": "spouse"}]},
        },
    },
    {
        "example_id": "b3_P_godchild_mixed_gift",
        "family": "tax_class_3",
        "amount": 129000,
        "tax_4300": 32700.0,
        "verify_tokens": ["129.000 Euro", "109.000 Euro", "32.700 Euro"],
        "case": {
            "example_id": "b3_P_godchild_mixed_gift",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 3, "net_acquisition": 129000, "taxable_acquisition": 109000,
            "ext": {"transfers": [{"kind": "gift", "grossValue": 129000, "taxClass": 3, "relationship": "other"}]},
        },
    },
    {
        "example_id": "b3_C_aunt_annuity_haerteklausel",
        "family": "tax_class_2",
        "amount": 105000,
        "tax_4300": 16250.0,
        "verify_tokens": ["105.000 Euro", "85.000 Euro", "16.250 Euro"],
        "case": {
            "example_id": "b3_C_aunt_annuity_haerteklausel",
            "wages": 0, "age": 65, "married": False, "children": [],
            "tax_class": 2, "net_acquisition": 105000, "taxable_acquisition": 85000,
            "ext": {"transfers": [{"kind": "gift", "grossValue": 105000, "taxClass": 2, "relationship": "aunt"}]},
        },
    },
    {
        "example_id": "b4_N_nephew_inheritance",
        "family": "tax_class_2",
        "amount": 55275,
        "tax_4300": 5280.0,
        "verify_tokens": ["55.275 Euro", "35.200 Euro", "5.280 Euro"],
        "case": {
            "example_id": "b4_N_nephew_inheritance",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 2, "net_acquisition": 55275, "taxable_acquisition": 35200,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 55275, "taxClass": 2, "relationship": "nephew"}]},
        },
    },
    {
        "example_id": "b4_G_greatniece_inheritance",
        "family": "tax_class_3",
        "amount": 42425,
        "tax_4300": 6720.0,
        "verify_tokens": ["42.425 Euro", "22.400 Euro", "6.720 Euro"],
        "case": {
            "example_id": "b4_G_greatniece_inheritance",
            "wages": 0, "age": 40, "married": False, "children": [],
            "tax_class": 3, "net_acquisition": 42425, "taxable_acquisition": 22400,
            "ext": {"transfers": [{"kind": "inheritance", "grossValue": 42425, "taxClass": 3, "relationship": "other"}]},
        },
    },
]

_VERIFIED = False


def _ensure_txt():
    global _VERIFIED
    if not (os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 5000):
        os.makedirs(RAW_DIR, exist_ok=True)
        src_pdf = next((p for p in PDF_CANDIDATES if os.path.exists(p) and os.path.getsize(p) > 5000), None)
        if src_pdf is None:
            import net
            st, data = net.fetch(URL)
            if st != 200 or not data.startswith(b"%PDF"):
                raise RuntimeError(f"Fetch failed: status={st}")
            src_pdf = os.path.join(RAW_DIR, "doc.pdf")
            with open(src_pdf, "wb") as f:
                f.write(data)
        subprocess.run(["pdftotext", "-layout", src_pdf, TXT_PATH], check=True)
    if not _VERIFIED:
        with open(TXT_PATH, encoding="utf-8", errors="replace") as f:
            txt = f.read()
        for ex in _EXAMPLES:
            for tok in ex["verify_tokens"]:
                if tok not in txt:
                    raise RuntimeError(f"Missing expected token {tok!r} for {ex[example_id]} in {TXT_PATH}")
        _VERIFIED = True
    return TXT_PATH


# 30 Nov: the kernel's transfers[] keys (registry/inputs.jsonl): value, relation, prior [{value, yearsBefore}], person. The brochure's
# tax class gives the relation (I child / spouse as stated, II = nephew, niece, aunt's niece: nieceNephew, III = unrelated); the prior gift of
# example b1_U (453,500 incl. the tax the donor bore) was made three years before ("Schenkung vor drei Jahren").
_REL = {(1, 'child'): 'child', (1, 'spouse'): 'spouse', (2, 'aunt'): 'nieceNephew', (2, 'nephew'): 'nieceNephew', (3, 'other'): 'unrelated'}


def _kernel_case(case):
    c = dict(case); ext = dict(c.get('ext') or {}); out = []
    for t in ext.get('transfers') or []:
        r = {'kind': t['kind'], 'value': t['grossValue'], 'relation': _REL.get((t.get('taxClass'), t.get('relationship')), 'unrelated'), 'person': 0}
        if t.get('priorGifts'): r['prior'] = [{'value': t['priorGifts'], 'yearsBefore': 3}]
        out.append(r)
    if out: ext['transfers'] = out; c['ext'] = ext
    return c


def points():
    _ensure_txt()
    return [
        {
            "family": ex["family"],
            "case": _kernel_case(ex["case"]),
            "amount": ex["amount"],
            "edges": [],
        }
        for ex in _EXAMPLES
    ]


def run(case):
    src = _ensure_txt()
    eid = case.get("example_id")
    for ex in _EXAMPLES:
        if eid and ex["example_id"] == eid:
            return {"outputs": {"4300": ex["tax_4300"]}, "raw_file": src}
    amt = case.get("net_acquisition")
    tc = case.get("tax_class")
    for ex in _EXAMPLES:
        if ex["case"]["net_acquisition"] == amt and ex["case"]["tax_class"] == tc:
            return {"outputs": {"4300": ex["tax_4300"]}, "raw_file": src}
    raise KeyError(f"Case not in published brochure examples: {case}")


def snap(x):
    return round(float(x), 2)
