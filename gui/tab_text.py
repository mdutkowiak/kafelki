# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import messagebox
from core.parsing_email import parse_email_sections
from core.parsing_table import parse_input_table
from core.error_handler import ErrorHandler

class TextTab(ctk.CTkFrame):
    def __init__(self, parent, app_context):
        super().__init__(parent)
        self.app = app_context
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        self._build_ui()

    def _build_ui(self):
        # Input Area
        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(1, weight=1)
        
        ctk.CTkLabel(input_frame, text="Wklej tekst (e-mail, TSV, tabela):").grid(row=0, column=0, sticky="w", padx=5)
        self.txt_in = ctk.CTkTextbox(input_frame, height=150)
        self.txt_in.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # Buttons
        btn_frame = ctk.CTkFrame(self)
        btn_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=5)
        
        ctk.CTkButton(btn_frame, text="Wyczyść", command=self.app.on_clear, fg_color="gray").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Przetwarzaj tekst", command=self.on_process_text).pack(side="right", padx=5)
        
        # Output Area
        output_frame = ctk.CTkFrame(self)
        output_frame.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(1, weight=1)
        
        ctk.CTkLabel(output_frame, text="Wynik SQL:").grid(row=0, column=0, sticky="w", padx=5)
        self.txt_out = ctk.CTkTextbox(output_frame, height=150)
        self.txt_out.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        self.copy_button = ctk.CTkButton(output_frame, text="Kopiuj SQL", command=self.on_copy, state="disabled")
        self.copy_button.grid(row=2, column=0, sticky="e", padx=5, pady=5)

    def on_process_text(self):
        raw_text = self.txt_in.get("1.0", "end").strip()
        if not raw_text:
            ErrorHandler.show_warning("Ostrzeżenie", "Pole tekstowe jest puste.")
            return
            
        try:
            all_rows = []
            
            # Try table format first (TSV, Markdown, etc.)
            table_rows = parse_input_table(raw_text)
            if table_rows:
                all_rows = table_rows
            else:
                # Try email format
                sections = parse_email_sections(raw_text)
                for section in sections:
                    all_rows.extend(section['rows'])
            
            if not all_rows:
                ErrorHandler.show_info("Info", "Nie znaleziono żadnych produktów.\n\nObsługiwane formaty:\n- Tabela TSV (z tabulatorami)\n- Email z sekcjami MC\n- Tabela Markdown")
                return
                
            self.app.process_data(all_rows)
            
        except Exception as e:
            ErrorHandler.show_error("Błąd przetwarzania", "Wystąpił błąd podczas analizy tekstu.", e)

    def on_copy(self):
        text = self.txt_out.get("1.0", "end").strip()
        if text:
            self.app.clipboard_clear()
            self.app.clipboard_append(text)
            self.app.update_status("Skopiowano SQL do schowka.")
