import customtkinter as ctk

from ui.theme import PRIMARY, WHITE


class HeroBanner(ctk.CTkFrame):
    def __init__(self, parent, command=None):
        super().__init__(
            parent,
            fg_color=PRIMARY,
            corner_radius=8,
            height=190,
        )

        self.command = command
        self.pack_propagate(False)
        self.create_banner()

    def create_banner(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=34, pady=26)

        ctk.CTkLabel(
            left,
            text="Inventory performance at a glance",
            font=("Segoe UI", 30, "bold"),
            text_color=WHITE,
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text=(
                "Monitor stock levels, supplier coverage, category value, "
                "and reorder risks from one operational dashboard."
            ),
            font=("Segoe UI", 15),
            justify="left",
            wraplength=720,
            text_color="#E0ECFF",
        ).pack(anchor="w", pady=14)

        ctk.CTkButton(
            left,
            text="Open Analytics",
            width=160,
            height=42,
            fg_color=WHITE,
            text_color=PRIMARY,
            hover_color="#F3F4F6",
            corner_radius=8,
            command=self.command,
        ).pack(anchor="w")

        right = ctk.CTkFrame(self, fg_color="transparent", width=260)
        right.pack(side="right", padx=34, pady=24)
        right.pack_propagate(False)

        ctk.CTkLabel(
            right,
            text="LIVE\nINSIGHTS",
            font=("Segoe UI", 32, "bold"),
            justify="center",
            text_color="#EAF2FF",
        ).pack(expand=True)
