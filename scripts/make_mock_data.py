"""MOCK DATA — generates FICTIONAL import profiles for the 54 African countries.

Only used to design the dashboard before the real UN Comtrade data is collected.
Every number produced here is random. Do not use it in any report.
"""

from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "mock"
rng = np.random.default_rng(7)

# iso3, English, Russian, French
COUNTRIES = [
    ("DZA", "Algeria", "Алжир", "Algérie"), ("AGO", "Angola", "Ангола", "Angola"),
    ("BEN", "Benin", "Бенин", "Bénin"), ("BWA", "Botswana", "Ботсвана", "Botswana"),
    ("BFA", "Burkina Faso", "Буркина-Фасо", "Burkina Faso"), ("BDI", "Burundi", "Бурунди", "Burundi"),
    ("CPV", "Cabo Verde", "Кабо-Верде", "Cap-Vert"), ("CMR", "Cameroon", "Камерун", "Cameroun"),
    ("CAF", "Central African Rep.", "ЦАР", "Centrafrique"), ("TCD", "Chad", "Чад", "Tchad"),
    ("COM", "Comoros", "Коморы", "Comores"), ("COG", "Congo", "Конго", "Congo"),
    ("COD", "DR Congo", "ДР Конго", "RD Congo"), ("CIV", "Côte d'Ivoire", "Кот-д'Ивуар", "Côte d'Ivoire"),
    ("DJI", "Djibouti", "Джибути", "Djibouti"), ("EGY", "Egypt", "Египет", "Égypte"),
    ("GNQ", "Equatorial Guinea", "Экв. Гвинея", "Guinée équatoriale"), ("ERI", "Eritrea", "Эритрея", "Érythrée"),
    ("SWZ", "Eswatini", "Эсватини", "Eswatini"), ("ETH", "Ethiopia", "Эфиопия", "Éthiopie"),
    ("GAB", "Gabon", "Габон", "Gabon"), ("GMB", "Gambia", "Гамбия", "Gambie"),
    ("GHA", "Ghana", "Гана", "Ghana"), ("GIN", "Guinea", "Гвинея", "Guinée"),
    ("GNB", "Guinea-Bissau", "Гвинея-Бисау", "Guinée-Bissau"), ("KEN", "Kenya", "Кения", "Kenya"),
    ("LSO", "Lesotho", "Лесото", "Lesotho"), ("LBR", "Liberia", "Либерия", "Liberia"),
    ("LBY", "Libya", "Ливия", "Libye"), ("MDG", "Madagascar", "Мадагаскар", "Madagascar"),
    ("MWI", "Malawi", "Малави", "Malawi"), ("MLI", "Mali", "Мали", "Mali"),
    ("MRT", "Mauritania", "Мавритания", "Mauritanie"), ("MUS", "Mauritius", "Маврикий", "Maurice"),
    ("MAR", "Morocco", "Марокко", "Maroc"), ("MOZ", "Mozambique", "Мозамбик", "Mozambique"),
    ("NAM", "Namibia", "Намибия", "Namibie"), ("NER", "Niger", "Нигер", "Niger"),
    ("NGA", "Nigeria", "Нигерия", "Nigeria"), ("RWA", "Rwanda", "Руанда", "Rwanda"),
    ("STP", "São Tomé and Príncipe", "Сан-Томе и Принсипи", "Sao Tomé-et-Principe"),
    ("SEN", "Senegal", "Сенегал", "Sénégal"), ("SYC", "Seychelles", "Сейшелы", "Seychelles"),
    ("SLE", "Sierra Leone", "Сьерра-Леоне", "Sierra Leone"), ("SOM", "Somalia", "Сомали", "Somalie"),
    ("ZAF", "South Africa", "ЮАР", "Afrique du Sud"), ("SSD", "South Sudan", "Южный Судан", "Soudan du Sud"),
    ("SDN", "Sudan", "Судан", "Soudan"), ("TZA", "Tanzania", "Танзания", "Tanzanie"),
    ("TGO", "Togo", "Того", "Togo"), ("TUN", "Tunisia", "Тунис", "Tunisie"),
    ("UGA", "Uganda", "Уганда", "Ouganda"), ("ZMB", "Zambia", "Замбия", "Zambie"),
    ("ZWE", "Zimbabwe", "Зимбабве", "Zimbabwe"),
]

# product group id, HS chapters, English, Russian, French
PRODUCTS = [
    ("cereals", "10", "Cereals", "Зерновые", "Céréales"),
    ("fuels", "27", "Mineral fuels", "Минеральное топливо", "Carburants"),
    ("fertilizers", "31", "Fertilizers", "Удобрения", "Engrais"),
    ("food_oils", "15-21", "Vegetable oils & food", "Масла и продовольствие", "Huiles et alimentaire"),
    ("iron_steel", "72-73", "Iron & steel", "Чёрные металлы", "Fer et acier"),
    ("wood_paper", "44-48", "Wood & paper", "Древесина и бумага", "Bois et papier"),
    ("chemicals", "28-39", "Chemicals & plastics", "Химия и пластмассы", "Chimie et plastiques"),
    ("machinery", "84-85", "Machinery & electronics", "Машины и электроника", "Machines et électronique"),
    ("vehicles", "87", "Vehicles", "Транспортные средства", "Véhicules"),
    ("pharma", "30", "Pharmaceuticals", "Фармацевтика", "Pharmacie"),
]

# Fictional archetypes of import structure (weights per product group)
ARCHETYPES = np.array([
    [9, 7, 2, 6, 3, 2, 4, 5, 4, 2],   # food & fuel importers
    [2, 5, 1, 2, 6, 2, 5, 10, 6, 2],  # industrial / mining economies
    [5, 3, 8, 4, 2, 2, 4, 4, 2, 3],   # agricultural economies
    [3, 4, 1, 5, 2, 3, 4, 5, 8, 2],   # coastal trade hubs
    [8, 3, 3, 5, 1, 1, 2, 3, 2, 7],   # low-income, food & health
], dtype=float)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    n = len(COUNTRIES)
    arch = rng.integers(0, len(ARCHETYPES), n)  # random on purpose: this is not a result
    shares = ARCHETYPES[arch] * rng.lognormal(0, 0.35, (n, len(PRODUCTS)))
    shares = shares / shares.sum(axis=1, keepdims=True)

    df = pd.DataFrame(shares, columns=[p[0] for p in PRODUCTS])
    df.insert(0, "iso3", [c[0] for c in COUNTRIES])
    df.insert(1, "name_en", [c[1] for c in COUNTRIES])
    df.insert(2, "name_ru", [c[2] for c in COUNTRIES])
    df.insert(3, "name_fr", [c[3] for c in COUNTRIES])
    df["imports_bn_usd"] = np.round(rng.lognormal(1.6, 1.1, n), 1)
    df["gdp_per_capita"] = np.round(rng.lognormal(7.6, 0.8, n), -1)
    df["population_m"] = np.round(rng.lognormal(2.6, 1.2, n), 1)
    df["import_growth"] = np.round(rng.normal(0.04, 0.05, n), 3)
    df.to_csv(OUT / "mock_country_profiles.csv", index=False)

    rca = pd.DataFrame(
        {
            "product": [p[0] for p in PRODUCTS],
            "hs": [p[1] for p in PRODUCTS],
            "name_en": [p[2] for p in PRODUCTS],
            "name_ru": [p[3] for p in PRODUCTS],
            "name_fr": [p[4] for p in PRODUCTS],
            "russia_rca": np.round(rng.uniform(0.2, 5.0, len(PRODUCTS)), 2),
        }
    )
    rca.to_csv(OUT / "mock_russia_rca.csv", index=False)
    print(f"{n} countries, {len(PRODUCTS)} product groups — FICTIONAL data written to {OUT}")


if __name__ == "__main__":
    main()
