"""Norway: Skatteetaten skattekalkulator (formueinntekt.skatt.skatteetaten.no), json endpoint. Kind json-api."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'NO_skattekalk2'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Inntektsskatt og trygdeavgift (Skatteetaten skattekalkulator)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://skattekalkulator.formueinntekt.skatt.skatteetaten.no/',
    'kind': 'json-api',
    'currency': 'NOK',
    'headings': {
        '1100': 'inntektsskatt (kommune, fylke, fellesskatt, trinnskatt)',
        '2100': 'trygdeavgift',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'older', 'income_key': 'wages', 'case': {'age': 62}},
    ],
    'range': [100000, 2000000],
    'step': 100,
    'edges': [],
}

INPUTS = {
    'arbeidsgiver.samledeYtelserFraArbeidsgiverPerBehandlingsart.beloep': 'wages',
    'skatteplikt.alder': 'age',
}

def snap(x):
    return int(round(x / 100.0)) * 100

def run(case):
    wages = int(round(case.get('wages', 0)))
    age = int(case.get('age', 40))
    key = {'year': 2026, 'wages': wages, 'age': age}
    payload = {
        'inntektsaar': 2026,
        'tekniskInntektsaar': 2026,
        'visningsdata': {
            'inntektsaar': 2026,
            'arbeidsgiver': [{
                'id': 'arbeidsgiver-id-1',
                'organisasjonsnavn': 'arbeidsgiver',
                'samledeYtelserFraArbeidsgiverPerBehandlingsart': [{
                    'id': 'loennstype-id-1',
                    'behandlingsart': 'LONN',
                    'beloep': {'beloepIValuta': str(wages)}
                }]
            }],
            'konto': [{'id': 'konto-id-1', 'bankensNavn': 'bankensNavn', 'kontonummer': 'kontonr', 'innskudd': {'beloepIValuta': '0'}}]
        },
        'skatteplikt': {
            'alder': age,
            'skattestedITiltakssone': False,
            'arbeidsfradragForUnge': False
        }
    }
    url = 'https://skattekalkulator.formueinntekt.skatt.skatteetaten.no/api/skattemelding-core/skatteberegner'

    def get():
        st, b = fetch(url, method='POST', data=json.dumps(payload), headers={'Content-Type': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:200] if b else ''))
        return b

    def parse(b):
        d = json.loads(b)
        br = d.get('beregningsresultat', {})
        bs = br.get('beregnetSkatt', {})
        so = bs.get('skattOgAvgift', {})

        kommune_fylke = float(so.get('inntektsskattTilKommuneOgFylkeskommune', {}).get('beloep', 0))
        fellesskatt = float(so.get('fellesskatt', {}).get('beloep', 0))
        trinnskatt = float(so.get('trinnskatt', {}).get('beloep', 0))
        income_tax = kommune_fylke + fellesskatt + trinnskatt

        trygdeavgift = float(so.get('sumTrygdeavgift', {}).get('beloep', 0))
        return {
            '1100': income_tax,
            '2100': trygdeavgift,
        }

    return cached(ID, key, get, parse)
