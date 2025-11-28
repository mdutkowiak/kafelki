# -*- coding: utf-8 -*-
import json
import os
import hashlib
import logging

CACHE_FILE = "ocr_cache.json"

class OCRCache:
    def __init__(self, app_root):
        self.cache_path = os.path.join(app_root, CACHE_FILE)
        self.cache = {}
        self.load()

    def load(self):
        if os.path.exists(self.cache_path):
            try:
                with open(self.cache_path, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
            except Exception as e:
                logging.error(f"Błąd wczytywania cache OCR: {e}")
                self.cache = {}

    def save(self):
        try:
            with open(self.cache_path, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Błąd zapisywania cache OCR: {e}")

    def _get_file_hash(self, file_path):
        """Oblicza hash MD5 pliku, aby wykryć zmiany."""
        hasher = hashlib.md5()
        try:
            with open(file_path, 'rb') as f:
                buf = f.read(65536)
                while len(buf) > 0:
                    hasher.update(buf)
                    buf = f.read(65536)
            return hasher.hexdigest()
        except Exception:
            return None

    def get(self, file_path):
        """Zwraca cached results lub None."""
        file_hash = self._get_file_hash(file_path)
        if not file_hash:
            return None
        
        cached_entry = self.cache.get(os.path.basename(file_path))
        if cached_entry and cached_entry.get('hash') == file_hash:
            return set(cached_entry.get('codes', []))
        return None

    def set(self, file_path, codes):
        """Zapisuje wyniki do cache."""
        file_hash = self._get_file_hash(file_path)
        if not file_hash:
            return
        
        self.cache[os.path.basename(file_path)] = {
            'hash': file_hash,
            'codes': list(codes)
        }
        self.save()
