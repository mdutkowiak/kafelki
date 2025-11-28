# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import os
import shutil
import threading
from PIL import Image, ImageTk
from core.matching import find_best_match_for_file
from core.error_handler import ErrorHandler

class RenamerTab(ctk.CTkFrame):
    def __init__(self, parent, app_context):
        super().__init__(parent)
        self.app = app_context
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.processing_thread = None
        self.stop_event = threading.Event()
        
        self._build_ui()

    def _build_ui(self):
        # Auto Frame
        auto_frame = ctk.CTkFrame(self)
        auto_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        auto_frame.columnconfigure(0, weight=1)
        
        ctk.CTkLabel(auto_frame, text="Część 1: Automatyczne dopasowanie (z OCR)", font=("Roboto", 14, "bold")).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self.rename_button = ctk.CTkButton(auto_frame, text="Uruchom automatyczne dopasowywanie", command=self.on_rename_files)
        self.rename_button.grid(row=1, column=0, sticky="ew", pady=5, padx=10)
        
        self.progress_bar = ctk.CTkProgressBar(auto_frame, orientation="horizontal")
        self.progress_bar.grid(row=2, column=0, sticky="ew", pady=5, padx=10)
        self.progress_bar.set(0)
        
        # Manual Frame
        manual_frame = ctk.CTkFrame(self)
        manual_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=(5,0))
        manual_frame.rowconfigure(1, weight=1)
        manual_frame.columnconfigure(0, weight=1)
        manual_frame.columnconfigure(2, weight=1)
        
        ctk.CTkLabel(manual_frame, text="Część 2: Ręczne przypisanie", font=("Roboto", 14, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", padx=10, pady=5)
        
        ctk.CTkLabel(manual_frame, text="Nieprzypisane pliki:").grid(row=1, column=0, sticky="w", padx=10)
        ctk.CTkLabel(manual_frame, text="Niewykorzystane produkty:").grid(row=1, column=2, sticky="w", padx=10)
        
        # Files List (using Listbox for now as ctk doesn't have one)
        files_frame = ctk.CTkFrame(manual_frame)
        files_frame.grid(row=2, column=0, sticky="nsew", padx=(10,0), pady=5)
        files_frame.rowconfigure(0, weight=1)
        files_frame.columnconfigure(0, weight=1)
        
        self.list_unmatched_files = tk.Listbox(files_frame, exportselection=False, bg="#2b2b2b", fg="white", selectbackground="#1f538d", highlightthickness=0, borderwidth=0)
        self.list_unmatched_files.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        
        files_sy = ttk.Scrollbar(files_frame, orient="vertical", command=self.list_unmatched_files.yview)
        files_sy.grid(row=0, column=1, sticky="ns")
        self.list_unmatched_files.config(yscrollcommand=files_sy.set)
        
        # Buttons & Preview
        manual_btns_frame = ctk.CTkFrame(manual_frame, fg_color="transparent")
        manual_btns_frame.grid(row=2, column=1, sticky="ns", padx=10)
        
        self.manual_rename_button = ctk.CTkButton(manual_btns_frame, text="-> Połącz ->", command=self.on_manual_rename)
        self.manual_rename_button.pack(expand=True)
        
        ctk.CTkButton(manual_btns_frame, text="Odśwież listy", command=self.on_refresh_lists, fg_color="gray").pack(pady=10)
        
        self.preview_label = ctk.CTkLabel(manual_btns_frame, text="Brak podglądu")
        self.preview_label.pack(pady=5)
        
        # Products Tree (using Treeview)
        products_frame = ctk.CTkFrame(manual_frame)
        products_frame.grid(row=2, column=2, sticky="nsew", padx=(0,10), pady=5)
        products_frame.rowconfigure(0, weight=1)
        products_frame.columnconfigure(0, weight=1)
        
        cols = ("name", "short")
        self.tree_unmatched_products = ttk.Treeview(products_frame, columns=cols, show="headings")
        self.tree_unmatched_products.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.tree_unmatched_products.heading("name", text="Nazwa produktu")
        self.tree_unmatched_products.heading("short", text="Kod krótki")
        self.tree_unmatched_products.column("name", width=250, anchor="w")
        self.tree_unmatched_products.column("short", width=80, anchor="center")
        
        prod_sy = ttk.Scrollbar(products_frame, orient="vertical", command=self.tree_unmatched_products.yview)
        prod_sy.grid(row=0, column=1, sticky="ns")
        self.tree_unmatched_products.config(yscrollcommand=prod_sy.set)
        
        self.list_unmatched_files.bind('<<ListboxSelect>>', self.on_selection_change)
        self.tree_unmatched_products.bind('<<TreeviewSelect>>', self.on_selection_change)
        
        # Folders Frame
        folders_frame = ctk.CTkFrame(self)
        folders_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(10, 5))
        folders_frame.columnconfigure(0, weight=1)
        folders_frame.columnconfigure(1, weight=1)
        
        ctk.CTkButton(folders_frame, text="Otwórz folder wejściowy (input)", command=lambda: self.app.open_folder(self.app.input_dir)).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(folders_frame, text="Otwórz folder wyjściowy (output)", command=lambda: self.app.open_folder(self.app.output_dir)).grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    def _unique_with_suffix(self, path: str) -> str:
        base, ext = os.path.splitext(path)
        i = 1
        while os.path.exists(f"{base}-{i}{ext}"):
            i += 1
        return f"{base}-{i}{ext}"

    def on_rename_files(self):
        if self.processing_thread and self.processing_thread.is_alive():
            return

        if not self.app.processed_data:
            ErrorHandler.show_warning("Brak danych", "Brak przetworzonych danych.")
            return
        if not self.app._initialize_ocr():
            return
            
        files_to_process = [f for f in os.listdir(self.app.input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if not files_to_process:
            self.on_refresh_lists()
            ErrorHandler.show_info("Info", "Brak plików graficznych w folderze 'input'.")
            return
            
        self.rename_button.configure(state="disabled")
        self.stop_event.clear()
        
        self.processing_thread = threading.Thread(target=self._run_rename_process, args=(files_to_process,))
        self.processing_thread.start()

    def _run_rename_process(self, files_to_process):
        self.app.used_product_codes.clear()
        mode, collision = self.app.move_mode_var.get(), self.app.collision_var.get()
        actions, conflicts, renamed, skipped = [], [], 0, 0
        
        total_files = len(files_to_process)
        self.app.after(0, lambda: self.progress_bar.set(0))
        
        for i, file in enumerate(files_to_process):
            if self.stop_event.is_set():
                break
                
            self.app.after(0, lambda f=file: self.app.update_status(f"Przetwarzanie: {f}..."))
            
            name_no_ext, src = os.path.splitext(file)[0], os.path.join(self.app.input_dir, file)
            
            match_row, reason = find_best_match_for_file(
                name_no_ext, 
                self.app.processed_data, 
                self.app.ocr_reader, 
                src,
                ocr_cache=self.app.ocr_cache
            )
            
            progress_val = (i + 1) / total_files
            
            if not match_row:
                conflicts.append(f"{file}: {reason}")
                skipped += 1
                self.app.after(0, lambda val=progress_val: self.progress_bar.set(val))
                continue
                
            self.app.used_product_codes.add(match_row['code'])
            dst = os.path.join(self.app.output_dir, match_row["filename"])
            action_log = ""
            
            if os.path.exists(dst):
                if collision == "skip":
                    skipped += 1
                    conflicts.append(f"Kolizja (pominięto): {os.path.basename(dst)}")
                    self.app.after(0, lambda val=progress_val: self.progress_bar.set(val))
                    continue
                elif collision == "overwrite":
                    action_log = f"PRZENIEŚ (nadpisz): {file} -> {os.path.basename(dst)} | {reason}"
                elif collision == "suffix":
                    new_dst = self._unique_with_suffix(dst)
                    action_log = f"PRZENIEŚ (sufiks): {file} -> {os.path.basename(new_dst)} | {reason}"
                    dst = new_dst
            else:
                action_log = f"PRZENIEŚ: {file} -> {os.path.basename(dst)} | {reason}"
                
            try:
                op = shutil.move if mode == "move" else shutil.copy2
                op(src, dst)
                renamed += 1
                actions.append(action_log)
            except Exception as e:
                skipped += 1
                conflicts.append(f"Błąd operacji na pliku {file}: {e}")
            
            self.app.after(0, lambda val=progress_val: self.progress_bar.set(val))
                
        self.app.after(0, lambda: self._finish_rename_process(renamed, skipped, conflicts))

    def _finish_rename_process(self, renamed, skipped, conflicts):
        self.progress_bar.set(0)
        summary = f"Automatycznie: {renamed} | Pomięto: {skipped} | Błędy: {len(conflicts)}"
        self.app.update_status(summary)
        self._populate_manual_assignment_ui()
        self.rename_button.configure(state="normal")
        
        if conflicts:
            pass

    def _populate_manual_assignment_ui(self):
        self.list_unmatched_files.delete(0, 'end')
        self.tree_unmatched_products.delete(*self.tree_unmatched_products.get_children())
        
        unmatched_files = [f for f in os.listdir(self.app.input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        for f in sorted(unmatched_files):
            self.list_unmatched_files.insert('end', f)
            
        unmatched_products = [p for p in self.app.processed_data if p['code'] not in self.app.used_product_codes]
        for p in unmatched_products:
            self.tree_unmatched_products.insert('', 'end', iid=p['code'], values=(p['name'], p['local']))
            
        if unmatched_files or unmatched_products:
            self.app.update_status(f"Gotowy do ręcznego łączenia. Pliki: {len(unmatched_files)}, Produkty: {len(unmatched_products)}")

    def on_refresh_lists(self):
        self._populate_manual_assignment_ui()
        self.app.update_status("Odświeżono listy.")

    def on_selection_change(self, event):
        file_sel = self.list_unmatched_files.curselection()
        prod_sel = self.tree_unmatched_products.selection()
        self.manual_rename_button.configure(state="normal" if file_sel and prod_sel else "disabled")
        
        if file_sel:
            fname = self.list_unmatched_files.get(file_sel[0])
            self._update_preview(os.path.join(self.app.input_dir, fname))
        else:
            self.preview_label.configure(image='', text="Brak podglądu")

    def _update_preview(self, image_path):
        try:
            img = Image.open(image_path)
            img.thumbnail((150, 150))
            photo = ctk.CTkImage(light_image=img, dark_image=img, size=img.size) # Use CTkImage
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo
        except Exception as e:
            self.preview_label.configure(image='', text="(Błąd podglądu)")

    def on_manual_rename(self):
        try:
            file_idx = self.list_unmatched_files.curselection()[0]
            selected_file = self.list_unmatched_files.get(file_idx)
            selected_prod_iid = self.tree_unmatched_products.selection()[0]
            product_data = next(p for p in self.app.processed_data if p['code'] == selected_prod_iid)
        except (IndexError, StopIteration):
            self.app.update_status("Błąd: Zaznaczenie jest nieprawidłowe.")
            return
            
        src = os.path.join(self.app.input_dir, selected_file)
        dst = os.path.join(self.app.output_dir, product_data['filename'])
        
        try:
            if os.path.exists(dst):
                if self.app.collision_var.get() == "skip":
                    ErrorHandler.show_info("Pominięto", f"Plik docelowy {product_data['filename']} już istnieje.")
                    return
                elif self.app.collision_var.get() == "suffix":
                    dst = self._unique_with_suffix(dst)
            
            op = shutil.move if self.app.move_mode_var.get() == "move" else shutil.copy2
            op(src, dst)
            
            self.app.update_status(f"Połączono: {selected_file} -> {os.path.basename(dst)}")
            self.app.used_product_codes.add(product_data['code'])
            self._populate_manual_assignment_ui()
        except Exception as e:
            ErrorHandler.show_error("Błąd", f"Nie udało się zmienić nazwy pliku.", e)
