"""Spain: AEAT 'Tipos impositivos en el IVA 2026' (general 21 %, reduced 10 %, super-reduced 4 %).
URL: https://sede.agenciatributaria.gob.es/Sede/iva/calculo-iva-repercutido-clientes/tipos-impositivos-iva.html
PDF: https://sede.agenciatributaria.gob.es/Sede/static_files/Sede/Tema/IVA/Tipos_IVA_2026.pdf (8 Oct 2026).
Fixed-point adapter (b65, 2 Dec 2026). Source saved once: raw/ES_sedetiposimpo/Tipos_IVA_2026.pdf.
Sweeps standard 21 % (other), reduced 10 % (food, water, transport, hotels, restaurants), and super-reduced 4 %
(books, newspapers, medicines) over net sale amounts. extra_points() records basic food staples at 4 % (Art. 91.Dos.1.1)
and charitable donations at 0 % (Art. 91.Cuatro), which need finer good categories."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ES_sedetiposimpo'
META = {
    'id': ID,
    'country': 'ES',
    'tax': 'VAT',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'EUR',
    'url': 'https://sede.agenciatributaria.gob.es/Sede/iva/calculo-iva-repercutido-clientes/tipos-impositivos-iva.html',
    'law_urls': ['https://sede.agenciatributaria.gob.es/Sede/static_files/Sede/Tema/IVA/Tipos_IVA_2026.pdf'],
    'headings': {'5111': 'IVA repercutido'},
    'families': [
        {'name': 'standard', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'reduced_food', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'food'}},
        {'name': 'reduced_water', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'water'}},
        {'name': 'reduced_transport', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'transport'}},
        {'name': 'reduced_hotels', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'hotels'}},
        {'name': 'reduced_restaurants', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'restaurants'}},
        {'name': 'superreduced_books', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'books'}},
        {'name': 'superreduced_newspapers', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'newspapers'}},
        {'name': 'superreduced_medicines', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'medicines'}},
    ],
    'extra_inputs': {
        'good': 'finer VAT supply category: basic_food_staples (4 % Art. 91.Dos.1.1) or charity_donation (0 % Art. 91.Cuatro)',
    },
}
INPUTS = {'base imponible': 'net', 'tipo de bien o servicio': 'good'}
NETS = [100, 1_000, 10_000, 100_000, 1_000_000]
CATEGORIES = [
    ('standard', 'other', 0.21),
    ('reduced_food', 'food', 0.10),
    ('reduced_water', 'water', 0.10),
    ('reduced_transport', 'transport', 0.10),
    ('reduced_hotels', 'hotels', 0.10),
    ('reduced_restaurants', 'restaurants', 0.10),
    ('superreduced_books', 'books', 0.04),
    ('superreduced_newspapers', 'newspapers', 0.04),
    ('superreduced_medicines', 'medicines', 0.04),
]


def points():
    pts = []
    for fam, good, rate in CATEGORIES:
        for n in NETS:
            pts.append(F.pt(fam, {'kind': 'supply', 'good': good, 'net': n}, n, {'5111': n * rate}))
    return F.number(pts)


def extra_points():
    out = []
    for n in NETS:
        out.append(F.pt('superreduced_basic_food', {'kind': 'supply', 'net': n, 'extra': {'good': 'basic_food_staples'}}, n, {'5111': n * 0.04}))
        out.append(F.pt('zero_donation', {'kind': 'supply', 'net': n, 'extra': {'good': 'charity_donation'}}, n, {'5111': 0.0}))
    return out


run = F.runner(ID, points, raw_name='Tipos_IVA_2026.pdf')


def snap(x):
    return round(x, 2)
