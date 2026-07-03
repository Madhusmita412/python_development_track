import customtkinter as ctk

from ui.theme import BORDER, CARD, TEXT, TEXT_LIGHT


class SummaryCard(ctk.CTkFrame):
    def __init__(self, parent, icon, title, color):
        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=128,
            width=250,
        )

        self.pack_propagate(False)
        self.color = color
        self.create_ui(icon, title)

    def create_ui(self, icon, title):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(14, 6))

        icon_frame = ctk.CTkFrame(
            top,
            width=42,
            height=38,
            fg_color=self.color,
            corner_radius=8,
        )
        icon_frame.pack(side="left")
        icon_frame.pack_propagate(False)

        ctk.CTkLabel(
            icon_frame,
            text=icon,
            font=("Segoe UI", 13, "bold"),
            text_color="white",
        ).pack(expand=True)

        ctk.CTkLabel(
            top,
            text=title,
            font=("Segoe UI", 15, "bold"),
            text_color=TEXT,
        ).pack(side="left", padx=12)

        self.value = ctk.CTkLabel(
            self,
            text="0",
            font=("Segoe UI", 26, "bold"),
            text_color=TEXT,
        )
        self.value.pack(anchor="w", padx=18)

        self.subtitle = ctk.CTkLabel(
            self,
            text="Awaiting data",
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        )
        self.subtitle.pack(anchor="w", padx=18, pady=(4, 14))

    def update_value(self, value):
        self.value.configure(text=value)

    def update_subtitle(self, text, color=TEXT_LIGHT):
        self.subtitle.configure(text=text, text_color=color)
