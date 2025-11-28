# -*- coding: utf-8 -*-
import logging
import customtkinter as ctk
import traceback

class ErrorHandler:
    @staticmethod
    def show_error(title, message, exception=None):
        logging.error(f"{title}: {message}")
        if exception:
            logging.error(traceback.format_exc())
            
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("500x300")
        dialog.attributes("-topmost", True)
        
        # Center the dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        ctk.CTkLabel(dialog, text=title, font=("Roboto", 18, "bold"), text_color="red").pack(pady=10)
        
        msg_frame = ctk.CTkScrollableFrame(dialog, height=150)
        msg_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        full_msg = message
        if exception:
            full_msg += f"\n\nSzczegóły:\n{str(exception)}"
            
        ctk.CTkLabel(msg_frame, text=full_msg, wraplength=450, justify="left").pack(anchor="w")
        
        ctk.CTkButton(dialog, text="OK", command=dialog.destroy).pack(pady=10)
        dialog.focus_set()
        dialog.grab_set()
        dialog.wait_window()

    @staticmethod
    def show_info(title, message):
        logging.info(f"{title}: {message}")
        # Use standard messagebox for simple info or custom dialog if preferred
        # For consistency, let's use a simple custom dialog
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.attributes("-topmost", True)
        
        ctk.CTkLabel(dialog, text=title, font=("Roboto", 16, "bold")).pack(pady=10)
        ctk.CTkLabel(dialog, text=message, wraplength=350).pack(pady=10, expand=True)
        ctk.CTkButton(dialog, text="OK", command=dialog.destroy).pack(pady=10)

    @staticmethod
    def show_warning(title, message):
        logging.warning(f"{title}: {message}")
        dialog = ctk.CTkToplevel()
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.attributes("-topmost", True)
        
        ctk.CTkLabel(dialog, text=title, font=("Roboto", 16, "bold"), text_color="orange").pack(pady=10)
        ctk.CTkLabel(dialog, text=message, wraplength=350).pack(pady=10, expand=True)
        ctk.CTkButton(dialog, text="OK", command=dialog.destroy).pack(pady=10)
