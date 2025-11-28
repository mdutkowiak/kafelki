# -*- coding: utf-8 -*-
import re
from .naming import slug_underscores

def detect_bakery_name(rows):
    """
    Zwraca slug piekarni wykryty z końca nazw (ostatnie słowo z wielkiej), lub pusty jeśli brak.
    rows: list[(name, long, short)]
    """
    names = [r[0] for r in rows]
    candidates = []
    for name in names:
        words = name.split()
        if not words:
            continue
        last = words[-1]
        if re.match(r'^[A-ZĄĆĘŁŃÓŚŻŹ][a-ząćęłńóśżź]+$', last):
            candidates.append(last)
    if not candidates:
        return ""
    bakery = max(set(candidates), key=candidates.count)
    return slug_underscores(bakery)
