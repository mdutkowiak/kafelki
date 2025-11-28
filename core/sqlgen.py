# -*- coding: utf-8 -*-
from .naming import transform_name, make_filename
from .bakery import detect_bakery_name
from .sorting import classic_polish_sort_key, natural_polish_sort_key
from .config import CATEGORY_COLLECTION, FIXED_SQL_SUFFIX

def process_rows(raw_rows, bakery_override: str = "", sort_mode: str = "natural", category_mode: str = "brak"):
    """
    raw_rows: list[(name, long_code, short_code)]
    Zwraca (items, sql_text)
    items: [{'name','code','local','filename'}]
    """
    bakery_override = (bakery_override or "").strip()
    bakery_detected = detect_bakery_name(raw_rows)
    bakery_name = bakery_override if bakery_override else bakery_detected

    items = []
    for name, code, local in raw_rows:
        code_clean = str(code).replace(" ", "")
        display_name, base_name, weight = transform_name(name, bakery_name)
        filename = make_filename(code_clean, base_name, weight, str(local or "").strip(), bakery_name)
        items.append({
            "name": display_name,
            "code": code_clean,
            "local": str(local or "").strip(),
            "filename": filename
        })

    if sort_mode == "classic":
        items.sort(key=lambda r: classic_polish_sort_key(r["name"]))
    else:
        items.sort(key=lambda r: natural_polish_sort_key(r["name"]))

    collection_id = CATEGORY_COLLECTION.get(category_mode, 12)

    sql_lines = []
    for idx, row in enumerate(items, start=1):
        name_sql = row["name"].replace("'", "''")
        sql_line = (
            "INSERT INTO `QuickSelect` (CollectionId,OrdinalNo,ItemType,ItemId,Name,ImagePath,TileWidth,TileHeight) "
            f"VALUES ({collection_id},{idx},3,{row['code']}, '{name_sql}', '{row['filename']}'{FIXED_SQL_SUFFIX}"
        )
        sql_lines.append(sql_line)

    return items, "\n".join(sql_lines)
