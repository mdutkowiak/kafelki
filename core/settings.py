# -*- coding: utf-8 -*-
import json
import os
import logging

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "sql_folder": "",
    "images_folder": "",
    "categories": {
        "1": "Owoce",
        "2": "Warzywa",
        "3": "Odpiek",
        "4": "Gabaryty",
        "5": "Cukierki",
        "6": "Woda",
        "12": "Piekarnia"
    }
}

class Settings:
    def __init__(self, app_root):
        self.app_root = app_root
        self.config_path = os.path.join(self.app_root, CONFIG_FILE)
        self.config = DEFAULT_CONFIG.copy()
        self.load()

    def load(self):
        logging.debug("Wczytywanie konfiguracji.")
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                self.config.update(loaded)
        except FileNotFoundError:
            logging.warning("Plik konfiguracyjny nie został znaleziony. Użyto wartości domyślnych.")
        except Exception as e:
            logging.error(f"Błąd wczytywania konfiguracji: {e}")

    def save(self):
        logging.debug("Zapisywanie konfiguracji.")
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Błąd zapisywania konfiguracji: {e}")

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
