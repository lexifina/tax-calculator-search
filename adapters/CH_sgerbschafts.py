"""Switzerland (Canton St. Gallen): Erbschaftssteuer-Rechner (Inheritance Tax Calculator).
URL: https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/erbschaftssteuer.html
Kind: html-form (POST to erbschaftssteuer.sendCQForm.html).
Computes 2026 St. Gallen cantonal inheritance tax (OECD 4300) under StG SG (sGS 811.1) Art. 146, 153, 154.
"""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_sgerbschafts"
URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/erbschaftssteuer.html"
POST_URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/erbschaftssteuer.sendCQForm.html"

REL_CODE = {
    "child": "0",
    "spouse": "12",
    "cohabitant": "14",
    "parent": "16",
    "sibling": "21",
    "unrelated": "38",
}

META = {
    "id": ID,
    "country": "CH",
    "tax": "inheritance tax",
    "name": "Canton St. Gallen Erbschaftssteuer-Rechner (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "case_kind": "transfer",
    "currency": "CHF",
    "headings": {"4300": "Erbschaftssteuer Kanton St. Gallen (CHF)"},
    "range": [0, 2000000],
    "step": 10000,
    "families": [
        {
            "name": "sg_inh_child",
            "income_key": "amount",
            "case": {"kind": "transfer", "transfer": "inheritance", "relation": "child", "asset_kind": "other", "date": "2026-06-01", "region": "SG"},
            "range": [50000, 200000],
            "step": 150000,
            "edges": [50000, 200000],
        },
        {
            "name": "sg_inh_parent",
            "income_key": "amount",
            "case": {"kind": "transfer", "transfer": "inheritance", "relation": "parent", "asset_kind": "other", "date": "2026-06-01", "region": "SG"},
            "range": [25000, 200000],
            "step": 175000,
            "edges": [10000, 25000, 50000, 100000, 200000],
        },
        {
            "name": "sg_inh_sibling",
            "income_key": "amount",
            "case": {"kind": "transfer", "transfer": "inheritance", "relation": "sibling", "asset_kind": "other", "date": "2026-06-01", "region": "SG"},
            "range": [25000, 200000],
            "step": 175000,
            "edges": [10000, 50000, 100000, 200000],
        },
        {
            "name": "sg_inh_unrelated",
            "income_key": "amount",
            "case": {"kind": "transfer", "transfer": "inheritance", "relation": "unrelated", "asset_kind": "other", "date": "2026-06-01", "region": "SG"},
            "range": [25000, 200000],
            "step": 175000,
            "edges": [10000, 50000, 100000, 200000],
        },
    ],
    "law_urls": [URL, "https://www.gesetzessammlung.sg.ch/app/de/texts_of_law/811.1"],
    "law_keywords": ["Erbschaftssteuer", "St. Gallen", "811.1", "Art. 153", "Art. 154"],
}

INPUTS = {
    "familyRelation": "Verwandtschaftsgrad (0=Sohn, 12=Ehegatte, 14=Konkubinat, 16=Vater, 21=Bruder, 38=Nicht verwandt)",
    "shareOfTheInheritance": "Erbanteil / Vermaechtnis (CHF)",
}

def _parse_chf(s):
    s = html.unescape(s).replace("'", "").replace("\u2019", "").replace(" ", "").replace("\xa0", "")
    return float(s)

def _parse(body):
    txt = body.decode("utf-8", "replace") if isinstance(body, bytes) else str(body)
    vals = {}
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", txt, re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", " ", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(1), re.S | re.I)]
        cells = [re.sub(r"\s+", " ", c) for c in cells if c]
        if len(cells) >= 2:
            num_m = re.search(r"-?\d[\d'\u2019]*\.\d{2}", cells[-1])
            if num_m:
                vals[cells[0]] = _parse_chf(num_m.group(0))
    if "Steuerbetrag" not in vals:
        if "steuerbefreit" in txt.lower() or "keine steuer" in txt.lower():
            return {"4300": 0.0}
        raise ValueError(f"Missing Steuerbetrag in SG inheritance response; keys={list(vals.keys())[:8]}")
    return {"4300": round(vals["Steuerbetrag"], 2)}

def run(case):
    rel = case.get("relation", "unrelated")
    code = REL_CODE[rel]
    amt = int(round(float(case.get("amount", 0))))
    key = {"relation": code, "amount": amt}
    def _fetch():
        data = {
            "action": "save",
            "familyRelation": code,
            "shareOfTheInheritance": str(amt),
            "steuerfreibetragGewaehrt": "no",
            "alleVermoegenswerteImKanton": "yes",
            "ausscheidungsquoteBekannt": "",
            "aktivenImKanton": "",
            "aktivenAndererKanton": "",
            "vermaechtnisse": "no",
            "calculate": "Berechnen",
        }
        status, body = fetch(POST_URL, method="POST", data=data, headers={"Origin": "https://www.sg.ch", "Referer": URL})
        if status != 200:
            raise FetchError(f"HTTP {status} from {POST_URL}")
        return body
    return cached(ID, key, _fetch, _parse, ext="html")

def snap(v):
    return int(round(v))
