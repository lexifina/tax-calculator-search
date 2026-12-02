"""ES_portalcalculador: Spain Seguridad Social - Calculadora de cuotas para empleadas del hogar.

Official portal:
https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/calculadorahogar
"""
import json
import os
import sys
import urllib.parse

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _base
import net

META = {
    "id": "ES_portalcalculador",
    "country": "ES",
    "tax": "social security contributions",
    "tax_year": 2024,
    "model_year": 2024,
    "url": "https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/calculadorahogar",
    "kind": "json-api",
    "currency": "EUR",
    "headings": {
        "2100": "totalTrabajador",
        "2200": "empleadorCuotaTotal",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 30, "married": False, "children": []}},
    ],
    "range": [18000, 100000],
    "step": 2000,
}

INPUTS = {
    "txtSalario": "wages (monthly = wages / 12, min 1424.50)",
}

API_URL = (
    "https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/calculadorahogar/inicio/"
    "!ut/p/z1/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zivQx8jTwcTYwC3L1cTQ0CXRydXQLMQtxDjc30w8EKzAMMLAyNTQz9Dcy8gQoMAxyDDELDjA28jfSjSNLvb2HibBDoahbq42rqYeztb0acfgMcwNGAsP4ovEpCzKEK8HkRVQEWP4AV4HFkcGqxfkFuaGiEQaanrqOiIgCYfQPB/p0/"
    "IZ7_2G1CH001OGTHD0QD98A2JG3081=CZ6_J0M2HA42PGJE50QDACDP6TGU36=NEaccionCalcular!CALCULAR==/"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    "Referer": "https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/calculadorahogar",
    "X-Requested-With": "XMLHttpRequest",
}


def _parse_num(s):
    if not s:
        return 0.0
    cleaned = str(s).replace(".", "").replace(",", ".").strip()
    return float(cleaned)


def run(case):
    wages = float(case.get("wages", 0))
    monthly = wages / 12.0
    if monthly < 1424.50:
        monthly = 1424.50

    txt_salario = f"{monthly:.2f}".replace(".", ",")

    params = {
        "tipoContrato": "I",
        "optSujetoAlta": "2",
        "optTipoJornada": "2",
        "optHorasSemMes": "",
        "txtHorasTrab": "",
        "optPactoPagoSal": "",
        "txtSalario": txt_salario,
        "optPagasExtra": "N",
        "txtImpPagasExtra": "",
        "optCuidadoFam": "2",
    }
    key = {"wages": wages, "txtSalario": txt_salario}

    def fetch_fn():
        url = API_URL + "?" + urllib.parse.urlencode(params)
        st, body = net.fetch(url, headers=HEADERS)
        if st != 200:
            raise RuntimeError(f"HTTP {st}: {body[:200]!r}")
        return body

    def parse_fn(raw_bytes):
        data = json.loads(raw_bytes.decode("utf-8"))
        worker_m = _parse_num(data.get("totalTrabajador", 0))
        employer_m = _parse_num(data.get("empleadorCuotaTotal", 0))
        return {
            "2100": round(worker_m * 12.0, 2),
            "2200": round(employer_m * 12.0, 2),
        }

    return _base.cached(META["id"], key, fetch_fn, parse_fn, ext="json")


def snap(x):
    return round(x, 2)
