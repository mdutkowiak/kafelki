# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import logging
import subprocess
from core.settings import Settings
from core.ocr_cache import OCRCache
from core.sqlgen import process_rows
from core.error_handler import ErrorHandler
from gui.tab_text import TextTab
from gui.tab_generator import GeneratorTab
from gui.tab_renamer import RenamerTab
from gui.tab_viewer import ViewerTab
from gui.settings_dialog import SettingsDialog

# --- KONFIGURACJA LOGOWANIA ---
log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_log.txt")
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path, 'w', 'utf-8'),
        logging.StreamHandler()
    ]
)

def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logging.critical("NIEPRZECHWYCONY WYJĄTEK:", exc_info=(exc_type, exc_value, exc_traceback))
    ErrorHandler.show_error("Krytyczny błąd", "Wystąpił nieoczekiwany błąd.", exc_value)

sys.excepthook = handle_exception

APP_TITLE = "Kafelki Helper v4.1"

def get_app_root() -> str:
    if getattr(sys, 'frozen', False):
        exe_path = os.path.dirname(sys.executable)
        return os.path.abspath(os.path.join(exe_path, ".."))
    else:
        return os.path.dirname(os.path.abspath(__file__))

class KafelkiHelperApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        logging.info("Inicjalizacja aplikacji Kafelki Helper.")
        self.title(APP_TITLE)
        self.app_root = get_app_root()
        
        # Settings
        self.settings = Settings(self.app_root)
        self.ocr_cache = OCRCache(self.app_root)
        self.CATEGORY_MAP = self.settings.get("categories")
        
        # Theme Setup - load from settings
        appearance_mode = self.settings.get("appearance_mode", "System")
        color_theme = self.settings.get("color_theme", "blue")
        ctk.set_appearance_mode(appearance_mode)
        ctk.set_default_color_theme(color_theme)
        
        # Directories
        self.input_dir = os.path.join(self.app_root, "input")
        self.output_dir = os.path.join(self.app_root, "output")
        os.makedirs(self.input_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.app_root, "assets"), exist_ok=True)
        
        # State Variables
        self.processed_data = []
        self.bakery_var = tk.StringVar(value="")
        self.move_mode_var = tk.StringVar(value="move")
        self.collision_var = tk.StringVar(value="suffix")
        self.sort_mode_var = tk.StringVar(value="natural")
        self.category_var = tk.StringVar(value="brak")
        self.ocr_reader = None
        self.used_product_codes = set()
        
        self.sql_folder_var = tk.StringVar(value=self.settings.get("sql_folder", ""))
        self.images_folder_var = tk.StringVar(value=self.settings.get("images_folder", ""))
        self.search_var = tk.StringVar()
        self.sql_filter_var = tk.StringVar()
        
        self._setup_icon()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        logging.info("Aplikacja została pomyślnie uruchomiona.")

    def _setup_icon(self):
        try:
            icon_path = os.path.join(self.app_root, "assets", "icon.ico")
            if os.path.exists(icon_path) and sys.platform.startswith("win"):
                self.iconbitmap(icon_path)
        except Exception as e:
            logging.warning(f"Nie udało się załadować ikony: {e}")

    def _build_ui(self):
        # Main Container
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_settings_frame()
        self._create_notebook()
        self._create_status_bar()
        self._update_widget_states()

    def _create_settings_frame(self):
        opts_frame = ctk.CTkFrame(self)
        opts_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        opts_frame.columnconfigure(7, weight=1)
        
        ctk.CTkLabel(opts_frame, text="Nagłówek:").grid(row=0, column=0, sticky="w", padx=(10, 5))
        ctk.CTkRadioButton(opts_frame, text="Brak", variable=self.category_var, value="brak").grid(row=0, column=1, sticky="w", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Owoce", variable=self.category_var, value="owoce").grid(row=0, column=2, sticky="w", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Warzywa", variable=self.category_var, value="warzywa").grid(row=0, column=3, sticky="w", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Odpiek", variable=self.category_var, value="odpiek").grid(row=0, column=4, sticky="w", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Woda", variable=self.category_var, value="woda").grid(row=0, column=5, sticky="w", padx=5)
        
        # Separator (simulated)
        ctk.CTkLabel(opts_frame, text="|").grid(row=0, column=6, sticky="ns", padx=10)
        
        ctk.CTkLabel(opts_frame, text="Sortowanie:").grid(row=0, column=7, sticky="e", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Naturalne", variable=self.sort_mode_var, value="natural").grid(row=0, column=8, sticky="w", padx=5)
        ctk.CTkRadioButton(opts_frame, text="Klasyczne (PL)", variable=self.sort_mode_var, value="classic").grid(row=0, column=9, sticky="w", padx=5)
        
        ctk.CTkLabel(opts_frame, text="|").grid(row=0, column=10, sticky="ns", padx=10)
        
        ctk.CTkLabel(opts_frame, text="Nazwa piekarni:").grid(row=0, column=11, sticky="e", padx=5)
        ctk.CTkEntry(opts_frame, textvariable=self.bakery_var, width=150).grid(row=0, column=12, sticky="ew", padx=(0, 5), pady=5)
        
        ctk.CTkButton(opts_frame, text="⚙ Opcje", command=self._open_settings, width=80).grid(row=0, column=13, padx=(0, 10))

    def _create_notebook(self):
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self.tab_view.add("Generator SQL")
        self.tab_view.add("Edytor Tabeli")
        self.tab_view.add("Narzędzie Zmiany Nazw")
        self.tab_view.add("Przeglądarka Kafelków")
        
        # Initialize tabs inside the tabview frames
        self.tab_text = TextTab(self.tab_view.tab("Generator SQL"), self)
        self.tab_text.pack(fill="both", expand=True)
        
        self.tab_generator = GeneratorTab(self.tab_view.tab("Edytor Tabeli"), self)
        self.tab_generator.pack(fill="both", expand=True)
        
        self.tab_renamer = RenamerTab(self.tab_view.tab("Narzędzie Zmiany Nazw"), self)
        self.tab_renamer.pack(fill="both", expand=True)
        
        self.tab_viewer = ViewerTab(self.tab_view.tab("Przeglądarka Kafelków"), self)
        self.tab_viewer.pack(fill="both", expand=True)

    def _create_status_bar(self):
        self.status_bar = ctk.CTkLabel(self, text="Gotowy.", anchor="w", fg_color=("gray85", "gray25"), corner_radius=5)
        self.status_bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))

    def update_status(self, message):
        self.status_bar.configure(text=f" {message}")
        self.update_idletasks()

    def _update_widget_states(self):
        has_data = bool(self.processed_data)
        state = "normal" if has_data else "disabled"
        if hasattr(self, 'tab_text'):
            self.tab_text.copy_button.configure(state=state)
        if hasattr(self, 'tab_renamer'):
            self.tab_renamer.rename_button.configure(state=state)
            self.tab_renamer.manual_rename_button.configure(state="disabled")

    def on_closing(self):
        logging.info("Zamykanie aplikacji.")
        self.settings.set("sql_folder", self.sql_folder_var.get())
        self.settings.set("images_folder", self.images_folder_var.get())
        self.settings.save()
        self.ocr_cache.save()
        self.destroy()

    def on_clear(self):
        self.tab_text.txt_in.delete("1.0", "end")
        self.tab_text.txt_out.delete("1.0", "end")
        self.processed_data = []
        self.category_var.set("brak")
        self.sort_mode_var.set("natural")
        self.bakery_var.set("")
        self.tab_generator.on_clear_tree()
        self.tab_renamer.list_unmatched_files.delete(0, 'end')
        self.tab_renamer.tree_unmatched_products.delete(*self.tab_renamer.tree_unmatched_products.get_children())
        self.update_status("Wyczyszczono wszystko i zresetowano ustawienia.")
        self._update_widget_states()

    def process_data(self, rows):
        if not rows:
            ErrorHandler.show_warning("Brak danych", "Brak danych do przetworzenia.")
            return
        try:
            processed, sql_text = process_rows(rows, self.bakery_var.get(), self.sort_mode_var.get(), self.category_var.get())
            self.processed_data = processed
            self.tab_text.txt_out.delete("1.0", "end")
            self.tab_text.txt_out.insert("1.0", sql_text)
            self.update_status(f"Gotowe. Wygenerowano {len(processed)} rekordów.")
        except Exception as e:
            self.processed_data = []
            ErrorHandler.show_error("Błąd przetwarzania", "Wystąpił błąd podczas generowania SQL.", e)
        finally:
            self._update_widget_states()

    def _initialize_ocr(self):
        if self.ocr_reader: return True
        try:
            import easyocr
        except ImportError:
            ErrorHandler.show_error("Brak biblioteki", "Biblioteka 'easyocr' nie jest zainstalowana.")
            return False
        
        try:
            self.update_status("Inicjalizacja silnika OCR...")
            self.ocr_reader = easyocr.Reader(['en'])
            self.update_status("Silnik OCR gotowy.")
            return True
        except Exception as e:
            ErrorHandler.show_error("Błąd OCR", "Nie udało się zainicjować OCR.", e)
            self.ocr_reader = None
            return False

    def open_folder(self, path):
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            ErrorHandler.show_error("Błąd", f"Nie można otworzyć folderu: {path}", e)

    def _open_settings(self):
        SettingsDialog(self)

def main():
    try:
        logging.info("================== Uruchomienie nowej sesji ==================")
        app = KafelkiHelperApp()
        app.minsize(1200, 800)
        app.mainloop()
    except Exception:
        logging.critical("Krytyczny błąd w pętli głównej aplikacji.", exc_info=True)

if __name__ == "__main__":
    main()