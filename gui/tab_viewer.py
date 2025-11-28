# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, filedialog
import customtkinter as ctk
import os
import re
from PIL import Image, ImageTk
from core.error_handler import ErrorHandler

class ViewerTab(ctk.CTkFrame):
    def __init__(self, parent, app_context):
        super().__init__(parent)
        self.app = app_context
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        
        self.sql_files = []
        self.products = []  # List of {'name', 'code', 'image_path'}
        self.filtered_products = []
        self.current_page = 0
        self.items_per_page = 25  # 5x5 grid
        
        self._build_ui()

    def _build_ui(self):
        # Top Controls
        top_frame = ctk.CTkFrame(self)
        top_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        top_frame.columnconfigure(1, weight=1)
        
        ctk.CTkButton(top_frame, text="Wybierz folder SQL", command=self._select_sql_folder).grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkLabel(top_frame, textvariable=self.app.sql_folder_var).grid(row=0, column=1, sticky="w", padx=5)
        
        ctk.CTkButton(top_frame, text="Wybierz folder Obrazków", command=self._select_images_folder).grid(row=1, column=0, padx=5, pady=5)
        ctk.CTkLabel(top_frame, textvariable=self.app.images_folder_var).grid(row=1, column=1, sticky="w", padx=5)
        
        # Filter & Search
        filter_frame = ctk.CTkFrame(self)
        filter_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)
        
        ctk.CTkLabel(filter_frame, text="Plik SQL:").grid(row=0, column=0, padx=5)
        self.combo_sql = ctk.CTkComboBox(filter_frame, variable=self.app.sql_filter_var, command=self._on_sql_file_select, values=["Wszystkie"])
        self.combo_sql.grid(row=0, column=1, sticky="ew", padx=5)
        
        ctk.CTkLabel(filter_frame, text="Szukaj:").grid(row=0, column=2, padx=5)
        self.entry_search = ctk.CTkEntry(filter_frame, textvariable=self.app.search_var)
        self.entry_search.grid(row=0, column=3, sticky="ew", padx=5)
        self.entry_search.bind("<Return>", self._on_search)
        ctk.CTkButton(filter_frame, text="Szukaj", command=self._on_search, width=80).grid(row=0, column=4, padx=5)
        
        # Scrollable Canvas Frame with Grid
        canvas_container = ctk.CTkFrame(self)
        canvas_container.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)
        canvas_container.rowconfigure(0, weight=1)
        canvas_container.columnconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(canvas_container, bg=self._get_bg_color(), highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        v_scroll = ttk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        v_scroll.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=v_scroll.set)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=self._get_bg_color())
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # Navigation
        nav_frame = ctk.CTkFrame(self)
        nav_frame.grid(row=3, column=0, sticky="ew", padx=5, pady=5)
        
        self.btn_prev = ctk.CTkButton(nav_frame, text="◀ Poprzednia", command=self._prev_page, width=120)
        self.btn_prev.pack(side="left", padx=5)
        
        self.lbl_page = ctk.CTkLabel(nav_frame, text="Strona 0 / 0")
        self.lbl_page.pack(side="left", expand=True)
        
        self.btn_next = ctk.CTkButton(nav_frame, text="Następna ▶", command=self._next_page, width=120)
        self.btn_next.pack(side="right", padx=5)

    def _get_bg_color(self):
        """Get background color based on theme"""
        mode = ctk.get_appearance_mode()
        return "#2b2b2b" if mode == "Dark" else "#ebebeb"

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _select_sql_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.app.sql_folder_var.set(path)
            self._load_sql_files()

    def _select_images_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.app.images_folder_var.set(path)
            self._update_tile_display()

    def _load_sql_files(self):
        folder = self.app.sql_folder_var.get()
        if not folder or not os.path.exists(folder):
            return
            
        self.sql_files = [f for f in os.listdir(folder) if f.lower().endswith('.sql')]
        self.combo_sql.configure(values=["Wszystkie"] + self.sql_files)
        self.app.sql_filter_var.set("Wszystkie")
        self._load_products()

    def _on_sql_file_select(self, event=None):
        self._load_products()

    def _load_products(self):
        """Load products from SQL files"""
        folder = self.app.sql_folder_var.get()
        if not folder or not os.path.exists(folder):
            return
            
        sql_filter = self.app.sql_filter_var.get()
        files_to_load = [sql_filter] if sql_filter and sql_filter != "Wszystkie" else self.sql_files
        
        self.products = []
        
        for sql_file in files_to_load:
            path = os.path.join(folder, sql_file)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Parse SQL INSERT statements
                # Format: INSERT INTO QuickSelect (...) VALUES (collection,ord,type,ItemId,'Name','ImagePath',...)
                pattern = r"VALUES\s*\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*(\d+)\s*,\s*'([^']+)'\s*,\s*'([^']+)'"
                matches = re.findall(pattern, content, re.IGNORECASE)
                
                for code, name, image_file in matches:
                    # Clean SQL escapes
                    name = name.replace("''", "'")
                    self.products.append({
                        'code': code,
                        'name': name,
                        'image_file': image_file
                    })
            except Exception as e:
                ErrorHandler.show_error("Błąd", f"Nie można wczytać {sql_file}", e)
        
        self.filtered_products = self.products[:]
        self.current_page = 0
        self._update_tile_display()

    def _on_search(self, event=None):
        search_text = self.app.search_var.get().strip().lower()
        
        if not search_text:
            self.filtered_products = self.products[:]
        else:
            self.filtered_products = [
                p for p in self.products 
                if search_text in p['name'].lower() or search_text in p['code']
            ]
        
        self.current_page = 0
        self._update_tile_display()

    def _update_tile_display(self):
        """Display tiles in 5x5 grid"""
        # Clear existing tiles
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.filtered_products:
            ctk.CTkLabel(self.scrollable_frame, text="Brak produktów do wyświetlenia").pack(pady=20)
            self.lbl_page.configure(text="Strona 0 / 0")
            return
        
        images_folder = self.app.images_folder_var.get()
        
        # Calculate pagination
        total_products = len(self.filtered_products)
        total_pages = (total_products + self.items_per_page - 1) // self.items_per_page
        start_idx = self.current_page * self.items_per_page
        end_idx = min(start_idx + self.items_per_page, total_products)
        
        page_products = self.filtered_products[start_idx:end_idx]
        
        # Create 5-column grid
        for idx, product in enumerate(page_products):
            row = idx // 5
            col = idx % 5
            
            tile = self._create_tile(self.scrollable_frame, product, images_folder)
            tile.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        # Update navigation
        self.lbl_page.configure(text=f"Strona {self.current_page + 1} / {total_pages}")
        self.btn_prev.configure(state="normal" if self.current_page > 0 else "disabled")
        self.btn_next.configure(state="normal" if self.current_page < total_pages - 1 else "disabled")

    def _create_tile(self, parent, product, images_folder):
        """Create a single product tile"""
        tile_frame = ctk.CTkFrame(parent, width=150, height=180, corner_radius=10)
        tile_frame.grid_propagate(False)
        
        # Code label at top
        code_label = ctk.CTkLabel(tile_frame, text=product['code'], font=("Roboto", 12, "bold"))
        code_label.pack(pady=(5, 0))
        
        # Image
        image_path = os.path.join(images_folder, product['image_file']) if images_folder else None
        
        if image_path and os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                img.thumbnail((120, 120))
                photo = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 120))
                img_label = ctk.CTkLabel(tile_frame, image=photo, text="")
                img_label.image = photo  # Keep reference
                img_label.pack(pady=5)
            except:
                placeholder = ctk.CTkLabel(tile_frame, text="[Brak obrazka]", width=120, height=120, fg_color="gray")
                placeholder.pack(pady=5)
        else:
            placeholder = ctk.CTkLabel(tile_frame, text="[Brak obrazka]", width=120, height=120, fg_color="gray")
            placeholder.pack(pady=5)
        
        # Product name
        name_label = ctk.CTkLabel(tile_frame, text=product['name'], font=("Roboto", 10), wraplength=140)
        name_label.pack(pady=(0, 5))
        
        return tile_frame

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self._update_tile_display()

    def _next_page(self):
        total_pages = (len(self.filtered_products) + self.items_per_page - 1) // self.items_per_page
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self._update_tile_display()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
