"""Names and short descriptions of the 3 groups of African countries (step 10).

Group numbers come from step 9 (k-means on CLR import shares, 1 = biggest group).
"""

from __future__ import annotations

GROUPS = {
    1: {
        "en": "Developing agrarian markets",
        "ru": "Развивающиеся аграрные рынки",
        "fr": "Marchés agricoles en développement",
        "short_fr": "Fort besoin d'engrais (×2,1) ; pays plus pauvres et plus peuplés "
                    "(Afrique de l'Ouest, Sahel, Afrique de l'Est).",
        "short_ru": "Высокая потребность в удобрениях (×2,1); более бедные и многонаселённые "
                    "страны (Западная Африка, Сахель, Восточная Африка).",
        "short_en": "High fertilizer needs (×2.1); poorer, more populous countries "
                    "(West Africa, Sahel, East Africa).",
    },
    2: {
        "en": "Diversified middle-income economies",
        "ru": "Диверсифицированные экономики со средним уровнем дохода",
        "fr": "Économies diversifiées à revenu intermédiaire",
        "short_fr": "Machines, textiles et produits manufacturés ; peu d'engrais (×0,6) "
                    "(Afrique australe, Maghreb, Égypte, pays pétroliers).",
        "short_ru": "Машины, текстиль и готовые изделия; мало удобрений (×0,6) "
                    "(Южная Африка, Магриб, Египет, нефтедобывающие страны).",
        "short_en": "Machinery, textiles and manufactures; few fertilizers (×0.6) "
                    "(Southern Africa, Maghreb, Egypt, oil producers).",
    },
    3: {
        "en": "Small island and port states",
        "ru": "Малые островные и портовые государства",
        "fr": "Petits États insulaires et portuaires",
        "short_fr": "Alimentation (×2,4), huiles (×2,1), véhicules (×1,7) ; presque pas "
                    "d'engrais (×0,1).",
        "short_ru": "Продовольствие (×2,4), масла (×2,1), транспортные средства (×1,7); "
                    "почти нет удобрений (×0,1).",
        "short_en": "Food (×2.4), oils (×2.1), vehicles (×1.7); almost no "
                    "fertilizers (×0.1).",
    },
}


def group_name(group: int, lang: str = "en") -> str:
    return GROUPS[group][lang]
