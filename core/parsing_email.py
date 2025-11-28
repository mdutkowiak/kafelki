# -*- coding: utf-8 -*-
import re
from .naming import slug_underscores, normalize_pl_ascii
from .config import CATEGORY_PREFIX, LOCALITY_MAP

SECTION_RE = re.compile(r'^\s*MC\s+(.+?):?\s*$', flags=re.IGNORECASE)
ALL_NET_RE = re.compile(r'^\s*cał[aą]\s+sie[cć]\s*$', flags=re.IGNORECASE)

def is_section_header(line: str):
    m = SECTION_RE.match(line)
    if m:
        return ('mc', m.group(1).strip())
    if ALL_NET_RE.match(line):
        return ('all', 'cała sieć')
    return None

def extract_products_from_section(lines, start_idx, end_idx):
    """
    Zwraca listę dictów: {name, long_code, short_code}
    Reguły:
      - 'nazwa ... <13 lub 6 cyfr>' lub '<kod> nazwa'
      - sam '<kod>' + następna linia 'nazwa'
      - 'PLU' lub 'PLU: <xxx>' -> short_code dla ostatniego produktu
      - 3-cyfrowe wiersze (pozycje) ignorowane
    """
    products = []
    by_long = {}
    last_prod = None

    i = start_idx
    while i < end_idx:
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        # PLU lub PLU: <num>
        m_plu = re.match(r'^PLU[: ]\s*(\d+)\s*$', line, flags=re.IGNORECASE)
        if m_plu and last_prod:
            last_prod['short_code'] = m_plu.group(1)
            i += 1
            continue

        # nazwa ... <kod>
        m_name_long = re.match(r'^(.+?)\s+(?:(\d{13})|(\d{6}))\s*$', line)
        if m_name_long:
            name = m_name_long.group(1).strip()
            long_code = m_name_long.group(2) or m_name_long.group(3)
            short_code = None
            prod = {'name': name, 'long_code': long_code, 'short_code': short_code}
            by_long[long_code] = prod
            products = list(by_long.values())
            last_prod = prod
            i += 1
            continue

        # <kod> nazwa
        m_long_name = re.match(r'^(?:(\d{13})|(\d{6}))\s+(.+)$', line)
        if m_long_name:
            long_code = m_long_name.group(1) or m_long_name.group(2)
            name = m_long_name.group(3).strip()
            short_code = None
            prod = {'name': name, 'long_code': long_code, 'short_code': short_code}
            by_long[long_code] = prod
            products = list(by_long.values())
            last_prod = prod
            i += 1
            continue

        # sam <kod> + następna linia nazwa
        m_long_only = re.match(r'^(?:(\d{13})|(\d{6}))\s*$', line)
        if m_long_only:
            long_code = m_long_only.group(1) or m_long_only.group(2)
            j = i + 1
            name = None
            while j < end_idx:
                nxt = lines[j].strip()
                if nxt:
                    if re.match(r'^PLU[: ]\s*\d+\s*$', nxt, flags=re.IGNORECASE):
                        break
                    name = nxt
                    break
                j += 1
            if name:
                short_code = None
                prod = {'name': name, 'long_code': long_code, 'short_code': short_code}
                by_long[long_code] = prod
                products = list(by_long.values())
                last_prod = prod
            i = j + 1 if name else i + 1
            continue

        # 3-cyfrowe pozycje ignorujemy
        if re.match(r'^\d{3}\s*$', line):
            i += 1
            continue

        i += 1

    return products

def parse_email_sections(text: str):
    """
    Zwraca listę sekcji:
    [{'type': 'mc'|'all', 'label': 'MC xyz'|'cała sieć', 'xyz': 'xyz' lub None,
      'rows': [(name, long, short), ...]}]
    """
    lines = text.splitlines()
    n = len(lines)
    sections = []
    headers = []
    for idx, ln in enumerate(lines):
        hdr = is_section_header(ln.strip())
        if hdr:
            typ, lab = hdr
            if typ == 'mc':
                xyz = lab
                headers.append((idx, typ, f"MC {xyz}".strip(), xyz))
            else:
                headers.append((idx, typ, 'cała sieć', None))
    if not headers:
        return []

    headers.append((n, 'end', '', None))

    for i in range(len(headers) - 1):
        start, typ, label, xyz = headers[i]
        end = headers[i + 1][0]
        prods = extract_products_from_section(lines, start + 1, end)
        if prods:
            rows = []
            for p in prods:
                rows.append((p['name'], p['long_code'], p.get('short_code') or ''))
            sections.append({
                'type': typ,
                'label': label,
                'xyz': xyz,
                'rows': rows
            })
    return sections

def split_localities(xyz_text: str):
    if not xyz_text:
        return []
    parts = [p.strip() for p in re.split(r'[;,]', xyz_text) if p.strip()]
    return parts

def map_locality(name: str) -> str:
    if name in LOCALITY_MAP:
        return LOCALITY_MAP[name]
    norm = normalize_pl_ascii(name).replace(" ", "")
    for k, v in LOCALITY_MAP.items():
        if normalize_pl_ascii(k).replace(" ", "").lower() == norm.lower():
            return v
    return slug_underscores(name)

def build_edit_targets_for_section(section, category_mode: str):
    """
    Zwraca listę nazw (prefiks+slug) do szybkiej edycji (OR).
    Zasady:
      - prefiks wg CATEGORY_PREFIX,
      - Krotoszyn: oiw/warzywa -> +7,+10; odpiek -> +6,
      - 'cała sieć' -> pustą listę (brak lokalizacji).
    """
    if section['type'] != 'mc':
        return []
    prefix = CATEGORY_PREFIX.get(category_mode, "")
    xyz = section['xyz'] or ""
    loc_names = split_localities(xyz)
    targets = []
    for loc in loc_names:
        slug = map_locality(loc)
        base = f"{prefix}{slug}" if prefix else slug
        if slug == "krotoszyn":
            if category_mode in ("owoce", "warzywa"):
                targets.extend([base, f"{base}7", f"{base}10"])
            elif category_mode == "odpiek":
                targets.extend([base, f"{base}6"])
            else:
                targets.append(base)
        else:
            targets.append(base)
    seen = set()
    uniq_targets = []
    for t in targets:
        if t not in seen:
            seen.add(t)
            uniq_targets.append(t)
    return uniq_targets

def build_or_line_for_section(section, category_mode: str):
    targets = build_edit_targets_for_section(section, category_mode)
    if not targets:
        return ""
    return " OR ".join(targets)
