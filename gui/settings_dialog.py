# -*- coding: utf-8 -*-
import customtkinter as ctk

class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Opcje")
        self.geometry("400x300")
        self.resizable(False, False)
        
        # Center window
        self.transient(parent)
        self.grab_set()
        
        self._build_ui()
        
    def _build_ui(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Theme Selection
        ctk.CTkLabel(main_frame, text="Motyw Kolorów:", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(0, 10))
        
        self.theme_var = ctk.StringVar(value=ctk.get_appearance_mode())
        
        theme_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        theme_frame.pack(fill="x", pady=5)
        
        ctk.CTkRadioButton(theme_frame, text="Systemowy", variable=self.theme_var, value="System", command=self._change_theme).pack(anchor="w", pady=2)
        ctk.CTkRadioButton(theme_frame, text="Jasny", variable=self.theme_var, value="Light", command=self._change_theme).pack(anchor="w", pady=2)
        ctk.CTkRadioButton(theme_frame, text="Ciemny", variable=self.theme_var, value="Dark", command=self._change_theme).pack(anchor="w", pady=2)
        
        # Color Theme Selection
        ctk.CTkLabel(main_frame, text="Schemat Kolorów:", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(20, 10))
        
        self.color_var = ctk.StringVar(value="blue")
        
        color_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        color_frame.pack(fill="x", pady=5)
        
        ctk.CTkRadioButton(color_frame, text="Niebieski", variable=self.color_var, value="blue", command=self._change_color).pack(anchor="w", pady=2)
        ctk.CTkRadioButton(color_frame, text="Zielony", variable=self.color_var, value="green", command=self._change_color).pack(anchor="w", pady=2)
        ctk.CTkRadioButton(color_frame, text="Ciemnoniebieski", variable=self.color_var, value="dark-blue", command=self._change_color).pack(anchor="w", pady=2)
        
        # Info
        info_label = ctk.CTkLabel(main_frame, text="Zmiany wymagają ponownego uruchomienia aplikacji", 
                                   font=("Roboto", 9), text_color="gray")
        info_label.pack(side="bottom", pady=(20, 0))
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=(10, 0))
        
        ctk.CTkButton(btn_frame, text="Zamknij", command=self.destroy, width=100).pack(side="right")

    def _change_theme(self):
        theme = self.theme_var.get()
        ctk.set_appearance_mode(theme)
        
        # Save to settings
        if hasattr(self.parent, 'settings'):
            self.parent.settings.set("appearance_mode", theme)
            self.parent.settings.save()

    def _change_color(self):
        color = self.color_var.get()
        # This requires restart to take effect
        if hasattr(self.parent, 'settings'):
            self.parent.settings.set("color_theme", color)
            self.parent.settings.save()
