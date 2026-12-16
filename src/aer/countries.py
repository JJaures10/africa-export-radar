"""The 54 African countries: ISO-3 code, UN M49 code (used by Comtrade), names in EN/RU/FR."""

from __future__ import annotations

import pandas as pd

# iso3, m49, English, Russian, French
AFRICA = [
    ("DZA", 12, "Algeria", "Алжир", "Algérie"),
    ("AGO", 24, "Angola", "Ангола", "Angola"),
    ("BEN", 204, "Benin", "Бенин", "Bénin"),
    ("BWA", 72, "Botswana", "Ботсвана", "Botswana"),
    ("BFA", 854, "Burkina Faso", "Буркина-Фасо", "Burkina Faso"),
    ("BDI", 108, "Burundi", "Бурунди", "Burundi"),
    ("CPV", 132, "Cabo Verde", "Кабо-Верде", "Cap-Vert"),
    ("CMR", 120, "Cameroon", "Камерун", "Cameroun"),
    ("CAF", 140, "Central African Rep.", "ЦАР", "Centrafrique"),
    ("TCD", 148, "Chad", "Чад", "Tchad"),
    ("COM", 174, "Comoros", "Коморы", "Comores"),
    ("COG", 178, "Congo", "Конго", "Congo"),
    ("COD", 180, "DR Congo", "ДР Конго", "RD Congo"),
    ("CIV", 384, "Côte d'Ivoire", "Кот-д'Ивуар", "Côte d'Ivoire"),
    ("DJI", 262, "Djibouti", "Джибути", "Djibouti"),
    ("EGY", 818, "Egypt", "Египет", "Égypte"),
    ("GNQ", 226, "Equatorial Guinea", "Экв. Гвинея", "Guinée équatoriale"),
    ("ERI", 232, "Eritrea", "Эритрея", "Érythrée"),
    ("SWZ", 748, "Eswatini", "Эсватини", "Eswatini"),
    ("ETH", 231, "Ethiopia", "Эфиопия", "Éthiopie"),
    ("GAB", 266, "Gabon", "Габон", "Gabon"),
    ("GMB", 270, "Gambia", "Гамбия", "Gambie"),
    ("GHA", 288, "Ghana", "Гана", "Ghana"),
    ("GIN", 324, "Guinea", "Гвинея", "Guinée"),
    ("GNB", 624, "Guinea-Bissau", "Гвинея-Бисау", "Guinée-Bissau"),
    ("KEN", 404, "Kenya", "Кения", "Kenya"),
    ("LSO", 426, "Lesotho", "Лесото", "Lesotho"),
    ("LBR", 430, "Liberia", "Либерия", "Liberia"),
    ("LBY", 434, "Libya", "Ливия", "Libye"),
    ("MDG", 450, "Madagascar", "Мадагаскар", "Madagascar"),
    ("MWI", 454, "Malawi", "Малави", "Malawi"),
    ("MLI", 466, "Mali", "Мали", "Mali"),
    ("MRT", 478, "Mauritania", "Мавритания", "Mauritanie"),
    ("MUS", 480, "Mauritius", "Маврикий", "Maurice"),
    ("MAR", 504, "Morocco", "Марокко", "Maroc"),
    ("MOZ", 508, "Mozambique", "Мозамбик", "Mozambique"),
    ("NAM", 516, "Namibia", "Намибия", "Namibie"),
    ("NER", 562, "Niger", "Нигер", "Niger"),
    ("NGA", 566, "Nigeria", "Нигерия", "Nigeria"),
    ("RWA", 646, "Rwanda", "Руанда", "Rwanda"),
    ("STP", 678, "São Tomé and Príncipe", "Сан-Томе и Принсипи", "Sao Tomé-et-Principe"),
    ("SEN", 686, "Senegal", "Сенегал", "Sénégal"),
    ("SYC", 690, "Seychelles", "Сейшелы", "Seychelles"),
    ("SLE", 694, "Sierra Leone", "Сьерра-Леоне", "Sierra Leone"),
    ("SOM", 706, "Somalia", "Сомали", "Somalie"),
    ("ZAF", 710, "South Africa", "ЮАР", "Afrique du Sud"),
    ("SSD", 728, "South Sudan", "Южный Судан", "Soudan du Sud"),
    ("SDN", 729, "Sudan", "Судан", "Soudan"),
    ("TZA", 834, "Tanzania", "Танзания", "Tanzanie"),
    ("TGO", 768, "Togo", "Того", "Togo"),
    ("TUN", 788, "Tunisia", "Тунис", "Tunisie"),
    ("UGA", 800, "Uganda", "Уганда", "Ouganda"),
    ("ZMB", 894, "Zambia", "Замбия", "Zambie"),
    ("ZWE", 716, "Zimbabwe", "Зимбабве", "Zimbabwe"),
]

assert len(AFRICA) == 54


def africa_table() -> pd.DataFrame:
    return pd.DataFrame(AFRICA, columns=["iso3", "m49", "name_en", "name_ru", "name_fr"])
