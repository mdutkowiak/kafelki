# -*- coding: utf-8 -*-
import re
from .naming import normalize_pl_ascii

def find_short_codes_in_image_ocr(image_path: str, ocr_reader) -> set:
    """Używa OCR do znalezienia wszystkich 3-cyfrowych liczb w obrazie."""
    if not ocr_reader:
        return set()
    try:
        results = ocr_reader.readtext(image_path, detail=0)
        found_codes = set()
        for text in results:
            codes_in_text = re.findall(r'\b(\d{3})\b', text)
            for code in codes_in_text:
                found_codes.add(code)
        return found_codes
    except Exception:
        return set()

def contains_code_token(haystack: str, code: str) -> bool:
    pattern = rf'\b{re.escape(str(code))}\b'
    return re.search(pattern, haystack) is not None

def normalize_for_match(s: str) -> str:
    s = normalize_pl_ascii(s.lower())
    return re.sub(r'[^a-z0-9]+', '', s)

def make_ngrams(s: str, n: int = 3) -> set:
    if len(s) < n: return set()
    return {s[i:i+n] for i in range(len(s) - n + 1)}

def jaccard(a: set, b: set) -> float:
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)

def fuzzy_name_similarity(file_base: str, product_name: str) -> float:
    f, p = normalize_for_match(file_base), normalize_for_match(product_name)
    f2, p2 = make_ngrams(f, 2), make_ngrams(p, 2)
    f3, p3 = make_ngrams(f, 3), make_ngrams(p, 3)
    # Dajemy większą wagę dopasowaniu 3-gramów
    score3 = jaccard(f3, p3)
    score2 = jaccard(f2, p2)
    return max(score3, score2 * 0.9) # Lekko faworyzuj dłuższe dopasowania

def find_best_match_for_file(
    base_name_no_ext: str, 
    processed_rows, 
    ocr_reader=None, 
    full_image_path=None,
    ocr_cache=None,
    name_sim_threshold: float = 0.45, 
    margin: float = 0.10
):
    """
    Priorytety dopasowania pliku do produktu:
      1. Nazwa pliku: Długi i krótki kod
      2. Nazwa pliku: Tylko długi kod
      3. OCR: Unikalny, 3-cyfrowy krótki kod znaleziony w obrazie
      4. Nazwa pliku: Tylko krótki kod
      5. Nazwa pliku: Podobieństwo "fuzzy" nazwy
      6. Nazwa pliku: Indeks porządkowy (fallback)
    """
    base_raw, base_lower = base_name_no_ext, base_name_no_ext.lower()
    both, only_long, only_short = [], [], []

    for row in processed_rows:
        code_long, code_short = str(row["code"]), str(row["local"])
        has_long = contains_code_token(base_lower, code_long)
        has_short = code_short and contains_code_token(base_lower, code_short)

        if has_long and has_short: both.append(row)
        elif has_long: only_long.append(row)
        elif has_short: only_short.append(row)

    if len(both) == 1: return both[0], "match: nazwa pliku (oba kody)"
    if len(only_long) == 1: return only_long[0], "match: nazwa pliku (długi kod)"

    if ocr_reader and full_image_path:
        ocr_codes = None
        if ocr_cache:
            ocr_codes = ocr_cache.get(full_image_path)
        
        if ocr_codes is None:
            ocr_codes = find_short_codes_in_image_ocr(full_image_path, ocr_reader)
            if ocr_cache:
                ocr_cache.set(full_image_path, ocr_codes)

        if len(ocr_codes) == 1:
            found_code = list(ocr_codes)[0]
            ocr_matches = [row for row in processed_rows if row["local"] == found_code]
            if len(ocr_matches) == 1:
                return ocr_matches[0], f"match: OCR (kod {found_code})"
            elif len(ocr_matches) > 1:
                return None, f"wieloznaczne (OCR znalazł kod {found_code}, ale pasuje do {len(ocr_matches)} produktów)"

    if len(only_short) == 1: return only_short[0], "match: nazwa pliku (krótki kod)"

    sims = sorted(
        [(fuzzy_name_similarity(base_raw, r["name"]), r) for r in processed_rows],
        reverse=True, key=lambda t: t[0]
    )
    if sims:
        best_sim, best_row = sims[0]
        second_sim = sims[1][0] if len(sims) > 1 else 0.0
        if best_sim >= name_sim_threshold and (best_sim - second_sim) >= margin:
            return best_row, f"match: podobieństwo nazwy (~{best_sim:.2f})"

    try:
        idx_val = int(base_lower)
        if 1 <= idx_val <= len(processed_rows):
            return processed_rows[idx_val - 1], "match: indeks porządkowy"
    except (ValueError, IndexError):
        pass

    if len(both) > 1: return None, f"wieloznaczne (oba kody): {len(both)}"
    if len(only_long) > 1: return None, f"wieloznaczne (długi kod): {len(only_long)}"
    if len(only_short) > 1: return None, f"wieloznaczne (krótki kod): {len(only_short)}"
    
    return None, "brak dopasowania"