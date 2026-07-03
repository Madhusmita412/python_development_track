from datetime import datetime

import customtkinter as ctk

from ui.theme import BORDER, CARD, PRIMARY, PRIMARY_HOVER, SUBTITLE_FONT, TEXT, TEXT_LIGHT, TITLE_FONT


class Header(ctk.CTkFrame):
    def __init__(self, parent, theme_callback=None, mode="Light"):
        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=108,
        )

        self.pack_propagate(False)
        self.theme_callback = theme_callback
        self.mode = mode
        self.create_header()

    def create_header(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=28, pady=18)

        ctk.CTkLabel(
            left,
            text="Retail Inventory Analytics",
            font=TITLE_FONT,
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="Inventory management and business intelligence platform",
            font=SUBTITLE_FONT,
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", pady=(6, 0))

        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", padx=25, pady=20)

        date = datetime.now().strftime("%d %b %Y")
        ctk.CTkLabel(
            right,
            text=date,
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT,
        ).pack(anchor="e", pady=(0, 8))

        switch = ctk.CTkSwitch(
            right,
            text="Light mode",
            progress_color=PRIMARY,
            button_color=PRIMARY,
            button_hover_color=PRIMARY_HOVER,
            command=self.toggle_theme,
        )
        switch.pack(anchor="e")
        if self.mode == "Light":
            switch.select()

    def toggle_theme(self):
        if self.theme_callback:
            self.theme_callback("Dark" if ctk.get_appearance_mode() == "Light" else "Light")
