# -*- coding: utf-8 -*-
import re
from .naming import normalize_pl_ascii

EXPECTED_HEADER_3 = ("nazwawariantu", "kodnazamowieniu", "kodlokalny")

def norm_colname(s: str) -> str:
    s = normalize_pl_ascii(s.lower())
    s = s.replace(" ", "").replace("_", "")
    return s

def is_header_row(cells):
    if len(cells) < 3:
        return False
    first3 = tuple(norm_colname(c) for c in cells[:3])
    return first3 == EXPECTED_HEADER_3

def split_markdown_row(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]

def is_md_separator(line: str):
    line = line.strip()
    if not line:
        return False
    parts = split_markdown_row(line) if '|' in line else [line]
    return all(set(p) <= {"-", ":"} and p for p in parts)

def parse_input_table(text: str):
    """
    Parser wejścia:
    - TSV, Markdown, trójki linii (Nazwa/Kod długi/Krótki)
    - Pary bez nagłówków: <kod długi> w linii, <nazwa> w następnej (krótki kod pusty)
    Zwraca listę (name, long_code, short_code).
    """
    lines_raw = [ln.rstrip() for ln in text.splitlines()]
    lines = [ln for ln in lines_raw if ln.strip()]
    if not lines:
        return []

    has_tabs = any("\t" in ln for ln in lines)
    has_pipes = any("|" in ln for ln in lines)

    rows = []

    # TSV
    if has_tabs:
        start_idx = 0
        first_cells = [c.strip() for c in lines[0].split("\t")]
        if is_header_row(first_cells):
            start_idx = 1
        for ln in lines[start_idx:]:
            parts = [p.strip() for p in ln.split("\t")]
            if len(parts) >= 3:
                rows.append((parts[0], parts[1], parts[2]))
        return rows

    # Markdown
    if has_pipes:
        idx = 0
        while idx < len(lines) and is_md_separator(lines[idx]):
            idx += 1
        start_idx = idx
        if start_idx < len(lines):
            first_cells = split_markdown_row(lines[start_idx])
            if is_header_row(first_cells):
                start_idx += 1
                if start_idx < len(lines) and is_md_separator(lines[start_idx]):
                    start_idx += 1
        for ln in lines[start_idx:]:
            if is_md_separator(ln):
                continue
            parts = split_markdown_row(ln)
            if len(parts) >= 3:
                rows.append((parts[0], parts[1], parts[2]))
        if rows:
            return rows

    # Pary: <kod długi> / <nazwa>
    def is_long_code(s):
        s0 = s.strip().replace(" ", "")
        return bool(re.fullmatch(r"\d{6,}", s0))

    pairs = []
    i = 0
    while i < len(lines) - 1:
        a = lines[i].strip()
        b = lines[i+1].strip()
        if is_long_code(a) and b and not is_long_code(b):
            pairs.append((b, a.replace(" ", ""), ""))  # name, long, short=""
            i += 2
        else:
            i += 1
    if pairs:
        return pairs

    # Trójki linii (fallback)
    if len(lines) >= 3:
        first3 = tuple(norm_colname(x) for x in lines[:3])
        if first3 == EXPECTED_HEADER_3:
            lines = lines[3:]
    i = 0
    while i + 2 < len(lines):
        name = lines[i].strip()
        code = lines[i+1].strip()
        local = lines[i+2].strip()
        rows.append((name, code, local))
        i += 3
    return rows
