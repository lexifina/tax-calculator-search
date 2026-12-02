"""Turkey: GİB 2026_Serbest_Meslek_Kazanci.pdf (2025 takvim yılı serbest meslek kazancı gelir vergisi tarifesi ve örnekleri).
URL: https://cdn.gib.gov.tr/api/gibportal-file/file/getFileResources?objectKey=arsiv/fileadmin/beyannamerehberi/2026/2026_Serbest_Meslek_Kazanci.pdf
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/TR_gib_843a/source.txt.
Published 2025 non-wage PIT tariff (Section 12, p. 20 / lines 789-813):
  <= 158,000 TL: 15%
  158,000 - 330,000 TL: 23,700 + 20% over 158,000
  330,000 - 800,000 TL: 58,100 + 27% over 330,000
  800,000 - 4,300,000 TL: 185,000 + 35% over 800,000
  > 4,300,000 TL: 1,410,000 + 40% over 4,300,000
Section 20 worked examples (ÖRNEK 1..7) and Section 10.1 example require inputs TR model lacks (rental income, actual Bağ-Kur,
health/education/donation deductions, disability allowance, 5% compliant taxpayer reduction) and sit in extra_points()."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TR_gib_843a'
META = {
    'id': ID,
    'country': 'TR',
    'tax': 'pit',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'TRY',
    'url': 'https://cdn.gib.gov.tr/api/gibportal-file/file/getFileResources?objectKey=arsiv/fileadmin/beyannamerehberi/2026/2026_Serbest_Meslek_Kazanci.pdf',
    'headings': {'1100': 'Hesaplanan gelir vergisi (2025 ücret dışı tarife)'},
    'families': [{'name': 'self_employed_tariff', 'income_key': 'selfEmployment', 'case': {'wages': 0}}],
    'extra_inputs': {
        'rental_income': 'GMSİ (konut/iş yeri kira geliri, %15 götürü gider)',
        'bagkur_paid': 'Actual Bağ-Kur premium deducted from taxable base',
        'deductions_gvk89': 'Health insurance, education/health (10% cap), Kızılay/Yeşilay donations',
        'disability_degree': 'GVK Art. 31 disability deduction (1st degree 118,800 TL/yr in 2025)',
        'compliant_5pct': 'GVK Mük. 121 5% tax discount for compliant taxpayers',
    },
    'note': '2025 calendar-year non-wage PIT schedule (Section 12) plus 8 worked examples from GİB Serbest Meslek Kazancı guide.',
}
INPUTS = {'Vergiye tabi serbest meslek kazancı (TL)': 'selfEmployment'}

TARIFF = [(158_000, 0.15), (330_000, 0.20), (800_000, 0.27), (4_300_000, 0.35), (None, 0.40)]
LEVELS = [100_000, 158_000, 250_000, 330_000, 500_000, 800_000, 1_500_000, 4_300_000, 6_000_000]


def points():
    out = []
    for x in LEVELS:
        out.append(F.pt('self_employed_tariff', {'wages': 0, 'selfEmployment': x}, x,
                        {'1100': F.brackets(x, TARIFF)}, [158_000, 330_000, 800_000, 4_300_000]))
    return F.number(out)


def extra_points():
    return [
        F.pt('ornek_1_rental', {'wages': 0, 'selfEmployment': 2_850_000, 'extra': {'rental_gross': 880_000}}, 2_850_000,
             {'1100': 1_164_300}, note='ÖRNEK 1: 2,850,000 SM + 748,000 net rent = 3,598,000 base'),
        F.pt('ornek_2_bagkur_health', {'wages': 0, 'selfEmployment': 2_086_500, 'extra': {'bagkur': 270_000, 'health_ins': 156_000}}, 2_086_500,
             {'1100': 486_175}, note='ÖRNEK 2: 3,185,000 - 1,098,500 - 270,000 - 156,000 = 1,660,500 base'),
        F.pt('ornek_3_kizilay', {'wages': 0, 'selfEmployment': 2_249_000, 'extra': {'donation_kizilay': 65_000}}, 2_249_000,
             {'1100': 669_400}, note='ÖRNEK 3: 2,249,000 - 65,000 = 2,184,000 base (1,040,000 Art. 18 exempt)'),
        F.pt('ornek_4_disability', {'wages': 0, 'selfEmployment': 2_613_000, 'extra': {'bagkur': 208_000, 'disability_deg1': 118_800}}, 2_613_000,
             {'1100': 705_170}, note='ÖRNEK 4: 2,613,000 - 208,000 - 118,800 = 2,286,200 base'),
        F.pt('ornek_5_workplace_rent', {'wages': 0, 'selfEmployment': 4_160_000, 'extra': {'workplace_rent_gross': 936_000}}, 4_160_000,
             {'1100': 1_672_240}, note='ÖRNEK 5: 4,160,000 + 795,600 net workplace rent = 4,955,600 base'),
        F.pt('ornek_6_art18_over4300k', {'wages': 0, 'selfEmployment': 4_316_000, 'extra': {'edu_health_paid': 494_000, 'edu_health_ded': 431_600}}, 4_316_000,
             {'1100': 1_264_540}, note='ÖRNEK 6: 4,316,000 - 431,600 = 3,884,400 base (tax before 837,590 wht)'),
        F.pt('ornek_7_compliant_5pct', {'wages': 0, 'selfEmployment': 4_196_400, 'extra': {'bagkur': 143_000, 'donation_yesilay': 26_000, 'compliant_5pct': True}}, 4_196_400,
             {'1100': 1_248_860.5}, note='ÖRNEK 7: 4,027,400 base -> 1,314,590 - 65,729.5 (5% discount) = 1,248,860.5'),
        F.pt('sec10_1_compliant_5pct', {'wages': 0, 'selfEmployment': 8_000_000, 'extra': {'other_income': 900_000, 'compliant_5pct': True}}, 8_000_000,
             {'1100': 3_103_945}, note='Sec 10.1: 8,900,000 base -> 3,250,000 - 146,055 (5% discount)'),
    ]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
