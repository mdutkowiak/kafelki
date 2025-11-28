# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import io

class ImportWizard(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Kreator Importu Danych")
        self.geometry("800x600")
        self.parsed_data = []
        
        self._build_ui()
        
    def _build_ui(self):
        # 1. Input Area
        input_frame = ttk.LabelFrame(self, text="1. Wklej dane (z Excela, notatnika, strony www)", padding="10")
        input_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.txt_input = tk.Text(input_frame, height=10)
        self.txt_input.pack(fill="both", expand=True)
        
        # 2. Options
        opts_frame = ttk.Frame(self, padding="10")
        opts_frame.pack(fill="x", padx=10)
        
        ttk.Label(opts_frame, text="Separator:").pack(side="left")
        self.sep_var = tk.StringVar(value="tab")
        ttk.Radiobutton(opts_frame, text="Tabulator (Excel)", variable=self.sep_var, value="tab", command=self.on_parse_preview).pack(side="left", padx=5)
        ttk.Radiobutton(opts_frame, text="Przecinek (,)", variable=self.sep_var, value="comma", command=self.on_parse_preview).pack(side="left", padx=5)
        ttk.Radiobutton(opts_frame, text="Średnik (;)", variable=self.sep_var, value="semicolon", command=self.on_parse_preview).pack(side="left", padx=5)
        ttk.Radiobutton(opts_frame, text="Pionowa kreska (|)", variable=self.sep_var, value="pipe", command=self.on_parse_preview).pack(side="left", padx=5)
        
        ttk.Button(opts_frame, text="Odśwież podgląd", command=self.on_parse_preview).pack(side="right")
        
        # 3. Column Mapping & Preview
        self.preview_frame = ttk.LabelFrame(self, text="2. Mapowanie kolumn i podgląd", padding="10")
        self.preview_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.mapping_container = ttk.Frame(self.preview_frame)
        self.mapping_container.pack(fill="x", pady=(0, 5))
        
        self.tree_preview = ttk.Treeview(self.preview_frame, show="headings", height=10)
        self.tree_preview.pack(fill="both", expand=True)
        
        # 4. Actions
        btn_frame = ttk.Frame(self, padding="10")
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(btn_frame, text="Anuluj", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Importuj dane", command=self.on_import).pack(side="right", padx=5)
        
        self.column_vars = []

    def on_parse_preview(self):
        raw_text = self.txt_input.get("1.0", "end-1c").strip()
        if not raw_text:
            return
            
        sep_map = {"tab": "\t", "comma": ",", "semicolon": ";", "pipe": "|"}
        delimiter = sep_map.get(self.sep_var.get(), "\t")
        
        try:
            reader = csv.reader(io.StringIO(raw_text), delimiter=delimiter)
            rows = list(reader)
        except Exception as e:
            messagebox.showerror("Błąd parsowania", str(e))
            return
            
        if not rows:
            return
            
        # Determine max columns
        max_cols = max(len(r) for r in rows)
        
        # Setup Treeview columns
        self.tree_preview["columns"] = [str(i) for i in range(max_cols)]
        for i in range(max_cols):
            self.tree_preview.heading(str(i), text=f"Kolumna {i+1}")
            self.tree_preview.column(str(i), width=100)
            
        self.tree_preview.delete(*self.tree_preview.get_children())
        for row in rows[:20]: # Show first 20 rows
            # Pad row if needed
            padded = row + [""] * (max_cols - len(row))
            self.tree_preview.insert("", "end", values=padded)
            
        # Setup Mapping Dropdowns
        for widget in self.mapping_container.winfo_children():
            widget.destroy()
            
        self.column_vars = []
        options = ["Ignoruj", "Kod (Długi)", "Nazwa", "Kod Krótki"]
        
        for i in range(max_cols):
            frame = ttk.Frame(self.mapping_container)
            frame.pack(side="left", padx=2)
            ttk.Label(frame, text=f"Kol {i+1}").pack()
            var = tk.StringVar(value="Ignoruj")
            
            # Auto-guess mapping
            if i == 0: var.set("Kod (Długi)")
            elif i == 1: var.set("Nazwa")
            elif i == 2: var.set("Kod Krótki")
            
            cb = ttk.Combobox(frame, textvariable=var, values=options, state="readonly", width=12)
            cb.pack()
            self.column_vars.append(var)
            
        self.parsed_data = rows

    def on_import(self):
        if not self.parsed_data:
            messagebox.showwarning("Brak danych", "Najpierw wklej dane i odśwież podgląd.")
            return
            
        mappings = [v.get() for v in self.column_vars]
        if "Kod (Długi)" not in mappings and "Nazwa" not in mappings:
             messagebox.showwarning("Brak mapowania", "Musisz przypisać przynajmniej 'Kod (Długi)' lub 'Nazwa'.")
             return
             
        result = []
        for row in self.parsed_data:
            item = {"code": "", "name": "", "local": ""}
            for i, col_val in enumerate(row):
                if i >= len(mappings): break
                map_type = mappings[i]
                val = col_val.strip()
                
                if map_type == "Kod (Długi)":
                    item["code"] = val
                elif map_type == "Nazwa":
                    item["name"] = val
                elif map_type == "Kod Krótki":
                    item["local"] = val
            
            if item["code"] or item["name"]:
                result.append(item)
                
        if self.callback:
            self.callback(result)
            
        self.destroy()
