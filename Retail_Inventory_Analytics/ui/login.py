import customtkinter as ctk

from ui.theme import BACKGROUND, BORDER, CARD, PRIMARY, TEXT, TEXT_LIGHT


class LoginWindow:
    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.authenticated = False
        self.root = ctk.CTk()
        self.root.title("Inventory Pro Login")
        self.root.geometry("520x420")
        self.root.resizable(False, False)
        self.root.configure(fg_color=BACKGROUND)

        self.build_ui()

    def build_ui(self):
        card = ctk.CTkFrame(
            self.root,
            fg_color=CARD,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
            width=390,
            height=320,
        )
        card.pack(expand=True)
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text="Inventory Pro",
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=32, pady=(30, 6))

        ctk.CTkLabel(
            card,
            text="Sign in to manage inventory analytics",
            font=("Segoe UI", 14),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", padx=32, pady=(0, 24))

        self.username = ctk.CTkEntry(
            card,
            width=326,
            height=42,
            placeholder_text="Username",
        )
        self.username.pack(padx=32, pady=(0, 12))
        self.username.insert(0, "admin")

        self.password = ctk.CTkEntry(
            card,
            width=326,
            height=42,
            placeholder_text="Password",
            show="*",
        )
        self.password.pack(padx=32, pady=(0, 12))

        self.message = ctk.CTkLabel(
            card,
            text="Use admin / admin123",
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        )
        self.message.pack(anchor="w", padx=34, pady=(0, 14))

        ctk.CTkButton(
            card,
            text="Login",
            height=42,
            width=326,
            corner_radius=8,
            fg_color=PRIMARY,
            command=self.login,
        ).pack(padx=32)

        self.root.bind("<Return>", lambda event: self.login())
        self.password.focus_set()

    def login(self):
        username = self.username.get().strip()
        password = self.password.get().strip()

        if username == "admin" and password == "admin123":
            self.authenticated = True
            self.root.destroy()
            return

        self.message.configure(
            text="Invalid username or password",
            text_color="#EF4444",
        )

    def run(self):
        self.root.mainloop()
        return self.authenticated
