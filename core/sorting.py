# -*- coding: utf-8 -*-

# Kolejność polskiego alfabetu
polish_alphabet_order = {
    'a': 1, 'ą': 2, 'b': 3, 'c': 4, 'ć': 5, 'd': 6, 'e': 7, 'ę': 8, 'f': 9, 'g': 10, 'h': 11, 'i': 12, 'j': 13,
    'k': 14, 'l': 15, 'ł': 16, 'm': 17, 'n': 18, 'ń': 19, 'o': 20, 'ó': 21, 'p': 22, 'q': 23, 'r': 24, 's': 25,
    'ś': 26, 't': 27, 'u': 28, 'v': 29, 'w': 30, 'x': 31, 'y': 32, 'z': 33, 'ź': 34, 'ż': 35
}

import re

def classic_polish_sort_key(s: str):
    return [polish_alphabet_order.get(c.lower(), ord(c)) for c in s]

def natural_polish_sort_key(s: str):
    """
    Naturalne sortowanie:
    - liczby traktowane jako całość (int),
    - cyfry > litery (PL) > inne znaki,
    - litery wg polskiego alfabetu.
    """
    tokens = re.findall(r'\d+|[^\d]+', s)
    key = []
    for tok in tokens:
        if tok.isdigit():
            key.append((0, int(tok)))
        else:
            chars = []
            for ch in tok:
                val = polish_alphabet_order.get(ch.lower())
                if val is not None:
                    chars.append((1, val))
                else:
                    chars.append((2, ord(ch)))
            key.append((1, chars))
    return key
