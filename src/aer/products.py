"""The 96 HS chapters grouped into 15 product families.

Why: with 54 countries, 96 variables would be far too many for clustering (most chapters
are tiny, noisy, and would drown the signal). Families keep apart the products where
Russia is a major exporter (cereals, fuels, fertilizers, iron & steel, wood, oils).
"""

from __future__ import annotations

# family id: (HS chapters, English, Russian, French)
FAMILIES = {
    "cereals": ([10, 11], "Cereals & flour", "Зерновые и мука", "Céréales et farine"),
    "fats_oils": ([15], "Fats & vegetable oils", "Жиры и масла", "Huiles et graisses"),
    "food_other": ([*range(1, 10), *range(12, 15), *range(16, 25)],
                   "Other food & beverages", "Прочее продовольствие", "Autres aliments et boissons"),
    "fuels": ([27], "Mineral fuels", "Минеральное топливо", "Carburants"),
    "fertilizers": ([31], "Fertilizers", "Удобрения", "Engrais"),
    "pharma": ([30], "Pharmaceuticals", "Фармацевтика", "Pharmacie"),
    "chemicals": ([28, 29, *range(32, 39)], "Chemicals", "Химическая продукция", "Chimie"),
    "plastics_rubber": ([39, 40], "Plastics & rubber", "Пластмассы и каучук",
                        "Plastiques et caoutchouc"),
    "wood_paper": ([*range(44, 50)], "Wood & paper", "Древесина и бумага", "Bois et papier"),
    "textiles": ([*range(50, 68)], "Textiles, clothing & shoes", "Текстиль и обувь",
                 "Textiles, vêtements, chaussures"),
    "iron_steel": ([72, 73], "Iron & steel", "Чёрные металлы", "Fer et acier"),
    "metals_minerals": ([25, 26, *range(68, 72), *range(74, 84)],
                        "Other metals & minerals", "Прочие металлы и минералы",
                        "Autres métaux et minéraux"),
    "machinery": ([84, 85], "Machinery & electronics", "Машины и электроника",
                  "Machines et électronique"),
    "vehicles": ([86, 87, 88, 89], "Vehicles & transport", "Транспортные средства",
                 "Véhicules et transport"),
    "other": ([41, 42, 43, *range(90, 100)], "Other manufactured goods", "Прочие товары",
              "Autres produits manufacturés"),
}

# Switch, decided at step 8: HS 71 (pearls, precious stones, gold, precious metals) may be
# investment or transit flows rather than goods the country consumes (e.g. Botswana, world
# hub for sorting rough diamonds: HS 71 = 28-35 % of its imports in 2019-2022).
EXCLUDE_PRECIOUS = False  # kept for now; clustering will be compared with and without
EXCLUDED_CHAPTERS = {71} if EXCLUDE_PRECIOUS else set()

CHAPTER_TO_FAMILY = {ch: fam for fam, (chs, *_) in FAMILIES.items() for ch in chs
                     if ch not in EXCLUDED_CHAPTERS}
FAMILY_IDS = list(FAMILIES)

# every HS chapter 1–99 belongs to exactly one family, or is explicitly excluded
assert set(range(1, 100)) - EXCLUDED_CHAPTERS - {77} <= set(CHAPTER_TO_FAMILY)
assert not EXCLUDED_CHAPTERS & set(CHAPTER_TO_FAMILY)


def family_names(lang: str = "en") -> dict[str, str]:
    i = {"en": 1, "ru": 2, "fr": 3}[lang]
    return {fam: v[i] for fam, v in FAMILIES.items()}
