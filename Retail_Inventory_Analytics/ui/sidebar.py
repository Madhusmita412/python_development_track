from pathlib import Path

import customtkinter as ctk
from PIL import Image

from ui.theme import ACTIVE, ACTIVE_TEXT, BORDER, SIDEBAR, TEXT, TEXT_LIGHT


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(
            parent,
            width=260,
            fg_color=SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )

        self.pack_propagate(False)
        self.callback = None
        self.logo_image = None
        self.base_dir = Path(__file__).resolve().parent.parent
        self.assets = self.base_dir / "assets"

        self.create_logo()
        self.create_menu()
        self.create_profile()

    def set_callback(self, callback):
        self.callback = callback

    def create_logo(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="x", padx=26, pady=(28, 34))

        logo_path = self.assets / "logo.png"
        if logo_path.exists():
            self.logo_image = ctk.CTkImage(
                light_image=Image.open(logo_path),
                dark_image=Image.open(logo_path),
                size=(72, 72),
            )
            ctk.CTkLabel(frame, image=self.logo_image, text="").pack(side="left")
        else:
            fallback = ctk.CTkFrame(frame, width=64, height=64, fg_color=ACTIVE, corner_radius=32)
            fallback.pack(side="left")
            fallback.pack_propagate(False)
            ctk.CTkLabel(
                fallback,
                text="IP",
                font=("Segoe UI", 20, "bold"),
                text_color=ACTIVE_TEXT,
            ).pack(expand=True)

        text = ctk.CTkFrame(frame, fg_color="transparent")
        text.pack(side="left", padx=14)

        ctk.CTkLabel(
            text,
            text="Inventory",
            font=("Segoe UI", 24, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            text,
            text="Pro",
            font=("Segoe UI", 24, "bold"),
            text_color=ACTIVE_TEXT,
        ).pack(anchor="w")

    def create_menu(self):
        menus = [
            ("dashboard", "Home"),
            ("inventory", "Inventory"),
            ("analytics", "Analytics"),
            ("reports", "Reports"),
            ("settings", "Settings"),
        ]

        self.buttons = {}
        menu_frame = ctk.CTkFrame(self, fg_color="transparent")
        menu_frame.pack(fill="x", padx=14)

        for page, label in menus:
            btn = ctk.CTkButton(
                menu_frame,
                text=label,
                height=54,
                fg_color="transparent",
                hover_color=ACTIVE,
                text_color=TEXT,
                anchor="w",
                corner_radius=8,
                font=("Segoe UI", 15, "bold" if page == "dashboard" else "normal"),
                command=lambda selected=page: self.highlight(selected),
            )
            btn.pack(fill="x", pady=6)
            self.buttons[page] = btn

        self.highlight("dashboard")

    def highlight(self, selected):
        selected = selected.lower()
        if selected == "home":
            selected = "dashboard"

        for page, btn in self.buttons.items():
            if page == selected:
                btn.configure(
                    fg_color=ACTIVE,
                    text_color=ACTIVE_TEXT,
                    font=("Segoe UI", 15, "bold"),
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=TEXT,
                    font=("Segoe UI", 15),
                )

        if self.callback:
            self.callback(selected)

    def create_profile(self):
        profile = ctk.CTkFrame(
            self,
            fg_color="#F8FAFC",
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
        )
        profile.pack(side="bottom", fill="x", padx=18, pady=20)

        row = ctk.CTkFrame(profile, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=14)

        initials = ctk.CTkFrame(row, width=44, height=44, fg_color=ACTIVE_TEXT, corner_radius=22)
        initials.pack(side="left")
        initials.pack_propagate(False)

        ctk.CTkLabel(
            initials,
            text="AU",
            font=("Segoe UI", 14, "bold"),
            text_color="white",
        ).pack(expand=True)

        details = ctk.CTkFrame(row, fg_color="transparent")
        details.pack(side="left", padx=12)

        ctk.CTkLabel(
            details,
            text="Admin User",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            details,
            text="admin@inventorypro.com",
            font=("Segoe UI", 11),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w")
