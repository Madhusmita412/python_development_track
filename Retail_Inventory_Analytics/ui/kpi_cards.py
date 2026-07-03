import customtkinter as ctk

from ui.theme import BORDER, CARD, TEXT, TEXT_LIGHT


class KPICard(ctk.CTkFrame):
    def __init__(self, parent, icon, title, value, subtitle, color):
        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=128,
        )

        self.pack_propagate(False)
        self.build_ui(icon, title, value, subtitle, color)

    def build_ui(self, icon, title, value, subtitle, color):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(16, 6))

        icon_badge = ctk.CTkFrame(top, width=38, height=30, fg_color=color, corner_radius=8)
        icon_badge.pack(side="left")
        icon_badge.pack_propagate(False)

        ctk.CTkLabel(
            icon_badge,
            text=icon,
            font=("Segoe UI", 13, "bold"),
            text_color="white",
        ).pack(expand=True)

        ctk.CTkLabel(
            top,
            text=title,
            font=("Segoe UI", 15, "bold"),
            text_color=TEXT,
        ).pack(side="left", padx=10)

        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=("Segoe UI", 28, "bold"),
            text_color=color,
        )
        self.value_label.pack(anchor="w", padx=18)

        self.subtitle = ctk.CTkLabel(
            self,
            text=subtitle,
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        )
        self.subtitle.pack(anchor="w", padx=18, pady=(0, 14))

    def update_value(self, value):
        self.value_label.configure(text=value)
