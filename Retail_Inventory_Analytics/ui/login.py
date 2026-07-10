import json
from pathlib import Path
from tkinter import StringVar

import customtkinter as ctk
from PIL import Image

from services.auth import Auth
from ui.dashboard import Dashboard
from ui.theme import PRIMARY, PRIMARY_HOVER


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class LoginWindow:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Inventory Pro - Retail Inventory Analytics Dashboard")
        self.root.geometry("1200x700")
        self.root.resizable(False, False)
        self.root.configure(fg_color="#F5F7FB")
        self.root.attributes("-alpha", 0.0)

        self.base_dir = Path(__file__).resolve().parent.parent
        self.remember_file = self.base_dir / "data" / "remembered_user.json"
        self.auth = Auth()
        self.password_visible = False
        self.loading_index = 0
        self.loading_dots = ("", ".", "..", "...")

        self.username_var = StringVar()
        self.password_var = StringVar()

        self.build_ui()
        self.load_remembered_user()
        self.root.bind("<Return>", lambda _event: self.login())
        self.root.after(40, self.fade_in)

    def build_ui(self):
        self.shadow = ctk.CTkFrame(
            self.root,
            fg_color="#DCE3EE",
            corner_radius=25,
            width=1128,
            height=628,
        )
        self.shadow.place(relx=0.5, rely=0.5, anchor="center", x=8, y=10)

        self.main_container = ctk.CTkFrame(
            self.root,
            fg_color="#FFFFFF",
            corner_radius=25,
            width=1120,
            height=620,
        )
        self.main_container.place(relx=0.5, rely=0.5, anchor="center")
        self.main_container.pack_propagate(False)

        self.left_panel = ctk.CTkFrame(
            self.main_container,
            fg_color="#FFFFFF",
            corner_radius=25,
            width=448,
        )
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)

        self.right_panel = ctk.CTkFrame(
            self.main_container,
            fg_color="#EEF5FF",
            corner_radius=25,
            width=672,
        )
        self.right_panel.pack(side="right", fill="both", expand=True, padx=(0, 0), pady=0)
        self.right_panel.pack_propagate(False)

        self.create_left_panel()
        self.create_right_panel()

    def create_left_panel(self):
        content = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=38, pady=(28, 18))

        brand = ctk.CTkFrame(content, fg_color="transparent")
        brand.pack(fill="x", pady=(0, 18))

        logo_path = self.base_dir / "assets" / "logo.png"
        if logo_path.exists():
            logo_image = ctk.CTkImage(Image.open(logo_path), size=(54, 54))
            self.logo_image = logo_image
            ctk.CTkLabel(brand, image=logo_image, text="").pack(side="left", padx=(0, 12))
        else:
            ctk.CTkLabel(
                brand,
                text="IP",
                width=54,
                height=54,
                fg_color="#EAF2FF",
                corner_radius=14,
                font=("Segoe UI", 18, "bold"),
                text_color=PRIMARY,
            ).pack(side="left", padx=(0, 12))

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            brand_text,
            text="Inventory Pro",
            font=("Segoe UI", 30, "bold"),
            text_color="#111827",
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand_text,
            text="Retail Inventory Analytics Dashboard",
            font=("Segoe UI", 13),
            text_color="#64748B",
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        self.login_card_shadow = ctk.CTkFrame(
            content,
            fg_color="#E8EEF8",
            corner_radius=22,
            width=372,
            height=426,
        )
        self.login_card_shadow.pack(pady=(0, 0))
        self.login_card_shadow.pack_propagate(False)

        self.login_card = ctk.CTkFrame(
            self.login_card_shadow,
            fg_color="#FFFFFF",
            corner_radius=22,
            border_width=1,
            border_color="#E5E7EB",
            width=364,
            height=418,
        )
        self.login_card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.login_card,
            text="Welcome Back 👋",
            font=("Segoe UI", 24, "bold"),
            text_color="#111827",
        ).pack(anchor="w", padx=28, pady=(26, 4))
        ctk.CTkLabel(
            self.login_card,
            text="Sign in to continue",
            font=("Segoe UI", 13),
            text_color="#64748B",
        ).pack(anchor="w", padx=28, pady=(0, 20))

        self.username_entry = self.create_icon_entry(
            self.login_card,
            icon="👤",
            placeholder="Username",
            textvariable=self.username_var,
        )
        self.username_entry.pack(fill="x", padx=28, pady=(0, 13))

        self.password_shell = self.create_icon_entry(
            self.login_card,
            icon="🔒",
            placeholder="Password",
            textvariable=self.password_var,
            show="*",
            include_eye=True,
        )
        self.password_shell.pack(fill="x", padx=28, pady=(0, 8))

        options = ctk.CTkFrame(self.login_card, fg_color="transparent", height=28)
        options.pack(fill="x", padx=28, pady=(0, 4))
        options.pack_propagate(False)

        self.remember_me = ctk.CTkCheckBox(
            options,
            text="Remember Me",
            width=120,
            checkbox_width=18,
            checkbox_height=18,
            corner_radius=5,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            border_color="#CBD5E1",
            font=("Segoe UI", 12),
            text_color="#334155",
        )
        self.remember_me.pack(side="left")

        forgot = ctk.CTkButton(
            options,
            text="Forgot Password?",
            width=112,
            height=24,
            fg_color="transparent",
            hover_color="#F1F5F9",
            text_color=PRIMARY,
            font=("Segoe UI", 12, "bold"),
            corner_radius=7,
            command=self.show_forgot_password,
        )
        forgot.pack(side="right")

        self.message = ctk.CTkLabel(
            self.login_card,
            text="",
            text_color="#EF4444",
            font=("Segoe UI", 12),
            height=18,
        )
        self.message.pack(anchor="w", padx=30, pady=(0, 5))

        self.login_button_shadow = ctk.CTkFrame(
            self.login_card,
            fg_color="#C7D8FF",
            corner_radius=14,
            width=308,
            height=50,
        )
        self.login_button_shadow.pack(pady=(0, 14))
        self.login_button_shadow.pack_propagate(False)

        self.login_button = ctk.CTkButton(
            self.login_button_shadow,
            text="Login",
            width=304,
            height=46,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=("Segoe UI", 15, "bold"),
            corner_radius=13,
            command=self.login,
        )
        self.login_button.place(relx=0.5, rely=0.43, anchor="center")
        self.login_button.bind("<Enter>", self.on_login_hover)
        self.login_button.bind("<Leave>", self.on_login_leave)
        self.login_button.bind("<ButtonPress-1>", self.on_login_press)
        self.login_button.bind("<ButtonRelease-1>", self.on_login_release)

        demo = ctk.CTkFrame(self.login_card, fg_color="#F8FAFC", corner_radius=14)
        demo.pack(fill="x", padx=28)
        ctk.CTkLabel(
            demo,
            text="Demo Account",
            font=("Segoe UI", 12, "bold"),
            text_color="#1E293B",
        ).pack(anchor="w", padx=14, pady=(9, 0))
        ctk.CTkLabel(
            demo,
            text="Username: admin     Password: admin123",
            font=("Segoe UI", 11),
            text_color="#64748B",
        ).pack(anchor="w", padx=14, pady=(1, 9))

        footer = ctk.CTkFrame(content, fg_color="transparent")
        footer.pack(side="bottom", fill="x")
        ctk.CTkLabel(
            footer,
            text="© 2026 Inventory Pro",
            font=("Segoe UI", 11),
            text_color="#94A3B8",
        ).pack()
        ctk.CTkLabel(
            footer,
            text="Version 1.0",
            font=("Segoe UI", 11),
            text_color="#94A3B8",
        ).pack(pady=(2, 0))

    def create_right_panel(self):
        hero = ctk.CTkFrame(
            self.right_panel,
            fg_color="#EAF2FF",
            corner_radius=25,
        )
        hero.pack(fill="both", expand=True, padx=18, pady=18)
        hero.pack_propagate(False)

        illustration_path = self.base_dir / "assets" / "login_illustration.png"
        if illustration_path.exists() and illustration_path.stat().st_size > 0:
            image = ctk.CTkImage(Image.open(illustration_path), size=(548, 330))
            self.hero_image = image
            ctk.CTkLabel(hero, image=image, text="").pack(pady=(26, 8))
        else:
            ctk.CTkLabel(
                hero,
                text="📦 📊 🚚",
                font=("Segoe UI Emoji", 86),
                text_color="#2563EB",
            ).pack(pady=(72, 36))

        ctk.CTkLabel(
            hero,
            text="Retail Inventory Analytics",
            font=("Segoe UI", 28, "bold"),
            text_color="#102033",
        ).pack(pady=(2, 8))

        ctk.CTkLabel(
            hero,
            text=(
                "Manage inventory efficiently using intelligent analytics, "
                "inventory tracking,\nsupplier management and business insights."
            ),
            justify="center",
            font=("Segoe UI", 14),
            text_color="#64748B",
        ).pack(pady=(0, 18))

        features = ctk.CTkFrame(hero, fg_color="transparent")
        features.pack(fill="x", padx=34)
        features.grid_columnconfigure((0, 1), weight=1, uniform="features")

        feature_items = [
            ("📦", "Inventory Management"),
            ("📊", "Business Analytics"),
            ("📈", "Reports & Insights"),
            ("🚚", "Supplier Tracking"),
        ]
        for index, (icon, title) in enumerate(feature_items):
            card = ctk.CTkFrame(
                features,
                fg_color="#FFFFFF",
                corner_radius=14,
                border_width=1,
                border_color="#DCE8FF",
                height=58,
            )
            card.grid(row=index // 2, column=index % 2, sticky="ew", padx=8, pady=7)
            card.pack_propagate(False)
            ctk.CTkLabel(
                card,
                text=icon,
                font=("Segoe UI Emoji", 22),
                width=40,
            ).pack(side="left", padx=(14, 8))
            ctk.CTkLabel(
                card,
                text=title,
                font=("Segoe UI", 13, "bold"),
                text_color="#1E293B",
            ).pack(side="left")

    def create_icon_entry(self, parent, icon, placeholder, textvariable, show="", include_eye=False):
        shell = ctk.CTkFrame(
            parent,
            fg_color="#F8FAFC",
            corner_radius=13,
            border_width=1,
            border_color="#D5DDE8",
            height=48,
        )
        shell.pack_propagate(False)

        ctk.CTkLabel(
            shell,
            text=icon,
            font=("Segoe UI Emoji", 16),
            width=36,
            text_color="#64748B",
        ).pack(side="left", padx=(10, 0))

        entry = ctk.CTkEntry(
            shell,
            textvariable=textvariable,
            placeholder_text=placeholder,
            show=show,
            border_width=0,
            fg_color="transparent",
            height=42,
            font=("Segoe UI", 13),
            text_color="#111827",
            placeholder_text_color="#94A3B8",
        )
        entry.pack(side="left", fill="both", expand=True, padx=(2, 8), pady=3)
        entry.bind("<FocusIn>", lambda _event, frame=shell: self.focus_entry(frame, True))
        entry.bind("<FocusOut>", lambda _event, frame=shell: self.focus_entry(frame, False))

        if include_eye:
            self.password_entry = entry
            self.eye_button = ctk.CTkButton(
                shell,
                text="👁",
                width=34,
                height=32,
                fg_color="transparent",
                hover_color="#EAF2FF",
                text_color="#64748B",
                font=("Segoe UI Emoji", 14),
                corner_radius=9,
                command=self.toggle_password,
            )
            self.eye_button.pack(side="right", padx=(0, 8))
        else:
            self.username_field = entry

        return shell

    def load_remembered_user(self):
        if not self.remember_file.exists():
            self.username_field.focus_set()
            return

        try:
            data = json.loads(self.remember_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self.username_field.focus_set()
            return

        username = data.get("username", "").strip()
        if username:
            self.username_var.set(username)
            self.remember_me.select()
            self.password_entry.focus_set()
        else:
            self.username_field.focus_set()

    def save_remembered_user(self, username):
        try:
            if self.remember_me.get():
                self.remember_file.parent.mkdir(parents=True, exist_ok=True)
                self.remember_file.write_text(
                    json.dumps({"username": username}, indent=2),
                    encoding="utf-8",
                )
            elif self.remember_file.exists():
                self.remember_file.unlink()
        except OSError:
            pass

    def show_forgot_password(self):
        self.message.configure(
            text="Contact your administrator to reset your password.",
            text_color="#2563EB",
        )

    def focus_entry(self, frame, focused):
        frame.configure(
            border_color=PRIMARY if focused else "#D5DDE8",
            fg_color="#FFFFFF" if focused else "#F8FAFC",
        )

    def toggle_password(self):
        self.password_visible = not self.password_visible
        self.password_entry.configure(show="" if self.password_visible else "*")
        self.eye_button.configure(text="🙈" if self.password_visible else "👁")

    def login(self):
        if self.login_button.cget("state") == "disabled":
            return

        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        self.message.configure(text="")

        if not username or not password:
            self.message.configure(text="Please enter username and password.", text_color="#EF4444")
            return

        if not self.auth.login(username, password):
            self.message.configure(text="Invalid username or password.", text_color="#EF4444")
            self.password_shell.configure(border_color="#EF4444")
            return

        self.save_remembered_user(username)
        self.login_button.configure(state="disabled", fg_color="#1D4ED8")
        self.animate_loading()
        self.root.after(1200, self.open_dashboard)

    def animate_loading(self):
        if self.login_button.cget("state") != "disabled":
            return
        dots = self.loading_dots[self.loading_index % len(self.loading_dots)]
        self.login_button.configure(text=f"Opening Dashboard{dots}")
        self.loading_index += 1
        self.root.after(220, self.animate_loading)

    def open_dashboard(self):
        self.root.destroy()
        dashboard = Dashboard()
        dashboard.run()

    def fade_in(self):
        alpha = min(self.root.attributes("-alpha") + 0.08, 1.0)
        self.root.attributes("-alpha", alpha)
        if alpha < 1.0:
            self.root.after(18, self.fade_in)

    def on_login_hover(self, _event=None):
        if self.login_button.cget("state") != "disabled":
            self.login_button_shadow.configure(fg_color="#BBD0FF")

    def on_login_leave(self, _event=None):
        self.login_button_shadow.configure(fg_color="#C7D8FF")

    def on_login_press(self, _event=None):
        if self.login_button.cget("state") != "disabled":
            self.login_button.place(relx=0.5, rely=0.48, anchor="center")

    def on_login_release(self, _event=None):
        self.login_button.place(relx=0.5, rely=0.43, anchor="center")

    def run(self):
        self.root.mainloop()
