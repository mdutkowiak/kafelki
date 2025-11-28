# -*- coding: utf-8 -*-
import re
import unicodedata

def normalize_pl_ascii(s: str) -> str:
    mapping = str.maketrans({
        'ą':'a','ć':'c','ę':'e','ł':'l','ń':'n','ó':'o','ś':'s','ż':'z','ź':'z',
        'Ą':'A','Ć':'C','Ę':'E','Ł':'L','Ń':'N','Ó':'O','Ś':'S','Ż':'Z','Ź':'Z'
    })
    s = s.translate(mapping)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return s

def slug_underscores(s: str) -> str:
    s = normalize_pl_ascii(s.lower())
    s = re.sub(r'[^a-z0-9]+', '_', s)
    s = re.sub(r'_+', '_', s).strip('_')
    return s

def slug_compact(s: str) -> str:
    s = normalize_pl_ascii(s.lower())
    return re.sub(r'[^a-z0-9]+', '', s)

def strip_bakery_tokens_from_text(text: str, bakery_slug: str) -> str:
    if not bakery_slug:
        return text
    tokens = {t for t in bakery_slug.split('_') if t}
    parts = re.findall(r'\w+|\W+', text, flags=re.UNICODE)
    out = []
    for p in parts:
        if re.match(r'\w', p, flags=re.UNICODE):
            token_norm = normalize_pl_ascii(p).lower()
            if token_norm in tokens:
                continue
            out.append(p)
        else:
            out.append(p)
    cleaned = ''.join(out)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

def transform_name(raw_name: str, bakery_slug: str = ""):
    """
    Buduje nazwę do SQL:
    - 'Buka' -> 'Bułka'
    - usuwa piekarnię z nazwy (tylko jeśli bakery_slug podany),
    - usuwa 'Włodek',
    - wyodrębnia wagę i dokleja ' <waga>g' na końcu.
    Zwraca (display_name, base_name, weight).
    """
    name = re.sub(r'^(Buka)(\b)', r'Bułka\2', raw_name, flags=re.IGNORECASE).strip()
    bakery_slug = slug_underscores(bakery_slug) if bakery_slug else ""
    if bakery_slug:
        name = strip_bakery_tokens_from_text(name, bakery_slug)
    name = re.sub(r'\bWłodek\b', '', name, flags=re.IGNORECASE)
    name = re.sub(r'\s+', ' ', name).strip()
    m = re.search(r'(\d+)\s*g\b', name, flags=re.IGNORECASE)
    weight = m.group(1) if m else ""
    base = name
    if m:
        base = (name[:m.start()] + name[m.end():]).strip()
        base = re.sub(r'\s+', ' ', base).strip()
    display = f"{base} {weight}g".strip() if weight else base
    return display, base, weight

def make_filename(code_no_spaces: str, base_name: str, weight: str, local_code: str, bakery_name: str) -> str:
    """
    Nazwa pliku: <kod_długi>_<nazwa_produktu>_<waga?>_[<kod_krótki>]_[piekarnia].jpg
    - krótki kod dodajemy tylko jeśli istnieje,
    - piekarnię dodajemy tylko jeśli istnieje; ze środka nazwy usuwamy ją (jeśli jest).
    """
    name_part = slug_underscores(base_name)
    bakery_slug = slug_underscores(bakery_name) if bakery_name and bakery_name.strip() else ""
    if bakery_slug:
        bakery_tokens = {t for t in bakery_slug.split('_') if t}
        product_tokens = [t for t in name_part.split('_') if t and t not in bakery_tokens]
        name_part_clean = "_".join(product_tokens)
    else:
        name_part_clean = name_part

    parts = [code_no_spaces]
    if name_part_clean:
        parts.append(name_part_clean)
    if weight:
        parts.append(f"{weight}g")
    if local_code and str(local_code).strip():
        parts.append(str(local_code).strip())
    if bakery_slug:
        parts.append(bakery_slug)
    return "_".join(parts).lower() + ".jpg"
