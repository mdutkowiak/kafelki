# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import ttk, filedialog
import csv
from .widgets import EditableTreeview
from .wizard_import import ImportWizard
from core.error_handler import ErrorHandler

class GeneratorTab(ctk.CTkFrame):
    def __init__(self, parent, app_context):
        super().__init__(parent)
        self.app = app_context
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        self._build_ui()

    def _build_ui(self):
        btn_frame = ctk.CTkFrame(self)
        btn_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5), padx=5)
        
        ctk.CTkButton(btn_frame, text="Dodaj wiersz", command=self.on_add_row, width=100).pack(side="left", padx=2, pady=2)
        ctk.CTkButton(btn_frame, text="Usuń zaznaczone", command=self.on_delete_selected, width=100, fg_color="red").pack(side="left", padx=2, pady=2)
        ctk.CTkButton(btn_frame, text="Wyczyść tabelę", command=self.on_clear_tree, width=100, fg_color="gray").pack(side="left", padx=2, pady=2)
        
        # Separator simulation
        ctk.CTkLabel(btn_frame, text="|").pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="Import z Kreatora", command=self.on_open_wizard, width=120).pack(side="left", padx=2, pady=2)
        ctk.CTkButton(btn_frame, text="Eksportuj do CSV", command=self.on_export_csv, width=120).pack(side="left", padx=2, pady=2)
        
        ctk.CTkButton(btn_frame, text="Generuj SQL z tabeli", command=self.on_process_generator, width=150).pack(side="right", padx=2, pady=2)
        
        # Treeview container (needed for scrollbar layout with ctk)
        tree_frame = ctk.CTkFrame(self)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)
        
        cols = ("long", "name", "short")
        self.tree_gen = EditableTreeview(tree_frame, columns=cols, show="headings", height=10)
        self.tree_gen.grid(row=0, column=0, sticky="nsew")
        self.tree_gen.heading("long", text="Kod długi")
        self.tree_gen.heading("name", text="Nazwa produktu")
        self.tree_gen.heading("short", text="Kod krótki (opcjonalnie)")
        self.tree_gen.column("long", width=160, anchor="w")
        self.tree_gen.column("name", width=480, anchor="w")
        self.tree_gen.column("short", width=160, anchor="w")
        
        self.tree_gen.insert("", "end", values=("", "", ""))
        
        gen_sy = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_gen.yview)
        gen_sy.grid(row=0, column=1, sticky="ns")
        self.tree_gen.configure(yscrollcommand=gen_sy.set)

    def on_add_row(self):
        self.tree_gen.insert("", "end", values=("", "", ""))
        last_item = self.tree_gen.get_children("")[-1]
        self.tree_gen.selection_set(last_item)
        self.tree_gen.focus(last_item)

    def on_delete_selected(self):
        if not self.tree_gen.selection():
            self.app.update_status("Zaznacz wiersze do usunięcia.")
            return
        for iid in self.tree_gen.selection():
            self.tree_gen.delete(iid)

    def on_clear_tree(self):
        self.tree_gen.delete(*self.tree_gen.get_children())
        self.tree_gen.insert("", "end", values=("", "", ""))

    def on_process_generator(self):
        rows = []
        for item in self.tree_gen.get_children():
            vals = self.tree_gen.item(item, "values")
            # vals = (code, name, local)
            if vals and (vals[0] or vals[1]):
                # process_rows expects (name, code, local)
                rows.append((vals[1], vals[0], vals[2]))
        
        if not rows:
            ErrorHandler.show_info("Info", "Tabela jest pusta.")
            return
            
        self.app.process_data(rows)

    def on_open_wizard(self):
        ImportWizard(self, self._on_wizard_data)

    def _on_wizard_data(self, data):
        for item in data:
            self.tree_gen.insert("", "end", values=(item.get("code", ""), item.get("name", ""), item.get("local", "")))

    def on_export_csv(self):
        rows = self.tree_gen.get_children()
        if not rows:
            ErrorHandler.show_info("Info", "Brak danych do eksportu.")
            return

        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv"), ("Wszystkie pliki", "*.*")])
        if not path:
            return

        try:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, delimiter=';') # Excel friendly delimiter for PL locale
                writer.writerow(["Kod długi", "Nazwa", "Kod krótki"])
                for item in rows:
                    writer.writerow(self.tree_gen.item(item, "values"))
            ErrorHandler.show_info("Sukces", f"Dane wyeksportowane do {path}")
        except Exception as e:
            ErrorHandler.show_error("Błąd", "Nie udało się zapisać pliku.", e)
