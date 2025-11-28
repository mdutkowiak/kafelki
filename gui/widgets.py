# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

class EditableTreeview(ttk.Treeview):
    """
    Standard ttk.Treeview with editable cells.
    Note: customtkinter does not have a Treeview widget, so we use ttk.Treeview
    and try to style it to match the theme.
    """
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.bind("<Double-1>", self.on_double_click)
        self.bind("<Control-c>", self.copy_cell)
        self.bind("<Control-x>", self.cut_cell)
        self.bind("<Control-v>", self.paste_cell)
        
        # Configure tag for selected row if needed
        # self.tag_configure('selected', background='lightblue')

    def on_double_click(self, event):
        region = self.identify("region", event.x, event.y)
        if region != "cell":
            return
            
        column = self.identify_column(event.x)
        row_id = self.identify_row(event.y)
        
        if not row_id or not column:
            return
            
        col_idx = int(column.replace("#", "")) - 1
        
        x, y, width, height = self.bbox(row_id, column)
        
        value = self.item(row_id, "values")[col_idx]
        
        # Use CTkEntry for editing
        entry = ctk.CTkEntry(self, width=width, height=height)
        entry.place(x=x, y=y)
        entry.insert(0, value)
        entry.focus()
        
        def save_edit(event):
            new_value = entry.get()
            current_values = list(self.item(row_id, "values"))
            current_values[col_idx] = new_value
            self.item(row_id, values=current_values)
            entry.destroy()
            
        def cancel_edit(event):
            entry.destroy()
            
        entry.bind("<Return>", save_edit)
        entry.bind("<FocusOut>", save_edit) # Save on blur
        entry.bind("<Escape>", cancel_edit)

    def copy_cell(self, event):
        sel_item = self.selection()
        if not sel_item: return
        # Copy logic (simplified)
        pass

    def cut_cell(self, event):
        pass

    def paste_cell(self, event):
        pass
