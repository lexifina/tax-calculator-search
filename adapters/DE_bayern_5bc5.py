import os, sys, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "DE_bayern_5bc5"
BASE_FORM = "https://www.steuerberechnung.bayern.de/Alterseinkuenfte-Rechner/2025"

META = {
    "id": ID,
    "country": "DE",
    "tax": "Personal income tax (Alterseinkünfte-Rechner)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": "https://www.lfst.bayern.de/steuerinfos/steuerberechnung/alterseinkuenfte-rechner",
    "kind": "html-form",
    "currency": "EUR",
    "headings": {"1100": "einkommensteuer"},
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40}},
        {"name": "married_employee", "income_key": "wages", "case": {"age": 40, "married": True}},
        {"name": "pensioner", "income_key": "pension", "case": {"age": 67}},
    ],
    "range": [1000, 120000],
    "step": 1,
    "edges": [12096, 17443, 68480, 277825],
    "law_urls": [],
    "law_keywords": ["Einkommensteuer", "Grundfreibetrag", "32a", "Alterseinkünfte"],
}

INPUTS = {
    "txtNA1": "wages",
    "txtRENTE1": "pension",
    "selALTERSENTLASTUNGSBETRAG1": "age",
    "VLG": "married",
    "selKINDER": "children",
}


def snap(x):
    return max(0, int(round(x)))


def _aeb_value(age):
    if age < 65:
        return "nein"
    val = 2025 - (age - 65)
    return str(max(2005, min(2025, val)))


def _parse(raw):
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw.decode("iso-8859-1", "replace")))
    m_est = re.search(r"Einkommensteuer:\s*([0-9.]+)\s*Euro", txt)
    if m_est:
        est = float(m_est.group(1).replace(".", ""))
    elif "keine Einkommensteuer an" in txt:
        est = 0.0
    else:
        raise FetchError("DE_bayern_5bc5: could not parse Einkommensteuer")
    m_zve = re.search(r"Zu versteuerndes Einkommen:\s*(-?[0-9.]+)\s*Euro", txt)
    zve = float(m_zve.group(1).replace(".", "")) if m_zve else 0.0
    return {"1100": est}


def run(case):
    wages = snap(case.get("wages", 0) or 0)
    pension = snap(case.get("pension", 0) or 0)
    age = int(case.get("age", 40) or 40)
    married = bool(case.get("married", False))
    children = max(0, int(case.get("children", 0) or 0))
    aeb = _aeb_value(age)
    key = {"wages": wages, "pension": pension, "aeb": aeb, "married": married, "children": children}

    def get_raw():
        fields = {
            "hidJAHR": "2025",
            "txtRENTE1": str(pension) if pension > 0 else "",
            "selRENTENBEGINN1": "2025",
            "txtRENTE20051": "",
            "txtRENTE2": "",
            "selRENTENBEGINN2": "2025",
            "txtRENTE20052": "",
            "txtPRENTE1": "",
            "selPERTRAGSANTEIL1": "0",
            "txtPRENTE2": "",
            "selPERTRAGSANTEIL2": "0",
            "txtALRENTE1": "",
            "selALERTRAGSANTEIL1": "999",
            "txtALRENTE2": "",
            "selALERTRAGSANTEIL2": "999",
            "txtPENSION1": "",
            "selVBEZMONATE1": "1",
            "selVBEZJAHR1": "2025",
            "txtVBEZERSTMONAT1": "",
            "txtVBEZSONDERZAHLUNG1": "",
            "txtPENSION2": "",
            "selVBEZMONATE2": "1",
            "selVBEZJAHR2": "2025",
            "txtVBEZERSTMONAT2": "",
            "txtVBEZSONDERZAHLUNG2": "",
            "txtNA1": str(wages) if wages > 0 else "",
            "txtVUV1": "",
            "txtWEITEREEK1": "",
            "selALTERSENTLASTUNGSBETRAG1": aeb,
            "txtVORSORGE": "",
            "txtSA": "",
            "txtAGB": "",
            "selKINDER": str(min(3, children)),
            "selGDB1": "0",
            "txtSONSTIGEABZUEGE": "",
            "cmdBERECHNEN": " Einkommensteuer berechnen ",
        }
        if married:
            fields.update({
                "txtNA2": "",
                "txtVUV2": "",
                "txtWEITEREEK2": "",
                "selALTERSENTLASTUNGSBETRAG2": "nein",
                "selGDB2": "0",
            })
            target = BASE_FORM + "/aekr_ergebnis2.asp"
        else:
            fields["chkALLEINERZIEHEND"] = str(min(6, children)) if children > 0 else "0"
            target = BASE_FORM + "/aekr_ergebnis1.asp"
        body_req = urllib.parse.urlencode(fields, encoding="iso-8859-1").encode("ascii")
        code, body = fetch(target, method="POST", data=body_req,
                           headers={"Content-Type": "application/x-www-form-urlencoded"})
        if code != 200:
            raise FetchError(f"HTTP {code}")
        return body

    return cached(ID, key, get_raw, _parse)
