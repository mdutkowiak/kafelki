# -*- coding: utf-8 -*-

# Mapowanie kategorii -> prefiks nazw plików
CATEGORY_PREFIX = {
    "brak": "",
    "owoce": "oiwmag",
    "warzywa": "oiwmag",
    "odpiek": "odpiekmag",
    "woda": "wodamag",
}

# Mapowanie kategorii -> CollectionId w SQL
CATEGORY_COLLECTION = {
    "brak": 12,
    "owoce": 1,
    "warzywa": 2,
    "odpiek": 3,
    "woda": 6,
}

# Mapowanie miejscowości do slugów (z uwzględnieniem wyjątków)
LOCALITY_MAP = {
    "Bolewicko": "bolewicko",
    "Borownica": "janow",
    "Brzeg": "brzeg",
    "Jastrowie": "jastrowie",
    "Kaliska": "kaliska",
    "Kaliszki": "koloniakawalek",
    "Krotoszyn": "krotoszyn",
    "Łobez": "lobez",
    "Lobez": "lobez",
    "Rzeszotary": "rzeszotary",
    "Sieroniowice": "sieroniowice",
    "Sierpc": "sierpc",
    "Wolbórz": "wolborz",
    "Wolborz": "wolborz",
}

# Sufiks SQL (stały)
FIXED_SQL_SUFFIX = ",1,1);"
