"""Lithuania: VAT (PVM - Pridetines vertes mokestis, 2026) via official EC TEDB & SME VAT Rules.
- European Commission TEDB VAT Search API (situationOn 2026/01/01, query date 2026/06/26):
  https://ec.europa.eu/taxation_customs/tedb/rest-api/vatSearch (saved in raw/LT_flvmilt4/tedb_lt_2026.json)
  Standard rate: 21.0%
  Reduced rates: 12.0% (hotels/accommodation, domestic regular-route passenger transport, cultural admission)
                 5.0% (pharmaceutical products / medicines, books, newspapers, periodicals)
- European Commission SME VAT Rules (Lithuania):
  https://sme-vat-rules.ec.europa.eu/national-vat-rules/lithuania-sme-rules_en (saved in raw/LT_flvmilt4/sme_lt.html)
  National annual VAT registration threshold: EUR 45,000.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'LT_flvmilt4'
META = {
    'id': ID,
    'country': 'LT',
    'tax': 'VAT (Pridetines vertes mokestis) - 21% standard, 12% reduced, 5% reduced, 0% export/exempt (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.vmi.lt/evmi/pvm-skaiciuokle',
    'headings': {'5111': 'VAT (Pridetines vertes mokestis), EUR'},
    'families': [
        {'name': 'standard_21', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'reduced_12_hotels', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'hotels'}},
        {'name': 'reduced_12_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'transport'}},
        {'name': 'reduced_5_books', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'books'}},
        {'name': 'reduced_5_medicines', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'medicines'}},
        {'name': 'reduced_5_newspapers', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'newspapers'}},
        {'name': 'exempt_health', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'health'}},
        {'name': 'export_0', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'export': True}},
    ],
    'law_urls': [
        'https://ec.europa.eu/taxation_customs/tedb/rest-api/vatSearch',
        'https://sme-vat-rules.ec.europa.eu/national-vat-rules/lithuania-sme-rules_en',
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://ec.europa.eu/taxation_customs/tedb/rest-api/vatSearch',
        'snapshot': '2026-06-26 (situationOn 2026/01/01)',
        'note': 'Official EC TEDB LT VAT rates (21% standard, 12% hotels/transport, 5% books/medicines/newspapers) and EC SME VAT Rules threshold (EUR 45,000); VMI portal blocked.',
    },
}
INPUTS = {'net amount': 'net', 'good': 'good', 'export': 'export'}

NETS = [100, 500, 1_000, 5_000, 10_000, 50_000]


def points():
    out = []
    for n in NETS:
        # 21% standard rate (PVM istatymas Art. 19(1), TEDB 2026/01/01)
        out.append(F.pt('standard_21', {'kind': 'supply', 'good': 'other', 'net': n}, n, {'5111': round(n * 0.21, 2)}, []))
        # 12% reduced rate: accommodation in hotels & similar establishments, domestic regular-route passenger transport
        out.append(F.pt('reduced_12_hotels', {'kind': 'supply', 'good': 'hotels', 'net': n}, n, {'5111': round(n * 0.12, 2)}, []))
        out.append(F.pt('reduced_12_transport', {'kind': 'supply', 'good': 'transport', 'net': n}, n, {'5111': round(n * 0.12, 2)}, []))
        # 5% reduced rate: books, pharmaceutical products / medicines, newspapers & periodicals
        out.append(F.pt('reduced_5_books', {'kind': 'supply', 'good': 'books', 'net': n}, n, {'5111': round(n * 0.05, 2)}, []))
        out.append(F.pt('reduced_5_medicines', {'kind': 'supply', 'good': 'medicines', 'net': n}, n, {'5111': round(n * 0.05, 2)}, []))
        out.append(F.pt('reduced_5_newspapers', {'kind': 'supply', 'good': 'newspapers', 'net': n}, n, {'5111': round(n * 0.05, 2)}, []))
        # Exempt supplies (health) and 0% exports
        out.append(F.pt('exempt_health', {'kind': 'supply', 'good': 'health', 'net': n}, n, {'5111': 0.0}, []))
        out.append(F.pt('export_0', {'kind': 'supply', 'good': 'other', 'export': True, 'net': n}, n, {'5111': 0.0}, []))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
