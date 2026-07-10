import customtkinter as ctk

from ui.theme import *


class StatCard(ctk.CTkFrame):
    """
    Professional KPI Card
    ---------------------------------------
    Example:

    💰 Revenue
    ₹2,45,600
    ▲ +18% This Month
    """

    def __init__(
        self,
        parent,
        title: str,
        value: str = "0",
        subtitle: str = "",
        icon: str = "📊",
        accent: str = PRIMARY,
    ):

        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=CARD_RADIUS,
            border_width=1,
            border_color=BORDER,
        )

        self.accent = accent

        self.configure(
            width=285,
            height=155
        )

        self.pack_propagate(False)

        self.default_color = CARD
        self.hover_color = CARD_HOVER

        self.build_ui()

        self.title.configure(text=title)
        self.value.configure(text=value)
        self.subtitle.configure(text=subtitle)
        self.icon.configure(text=icon)

        self.bind_events()

    # ---------------------------------------------------
    # UI
    # ---------------------------------------------------

    def build_ui(self):

        self.container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18
        )

        # -------------------------
        # Top
        # -------------------------

        top = ctk.CTkFrame(
            self.container,
            fg_color="transparent"
        )

        top.pack(fill="x")

        self.icon_box = ctk.CTkFrame(
            top,
            width=54,
            height=54,
            fg_color=self.accent,
            corner_radius=14
        )

        self.icon_box.pack(side="left")

        self.icon_box.pack_propagate(False)

        self.icon = ctk.CTkLabel(
            self.icon_box,
            text="📊",
            font=("Segoe UI Emoji", 22),
            text_color="white"
        )

        self.icon.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.title = ctk.CTkLabel(
            top,
            text="Title",
            font=CARD_TITLE_FONT,
            text_color=TEXT_LIGHT
        )

        self.title.pack(
            side="right",
            padx=8
        )

        # -------------------------
        # Value
        # -------------------------

        self.value = ctk.CTkLabel(
            self.container,
            text="0",
            font=CARD_VALUE_FONT,
            text_color=TEXT
        )

        self.value.pack(
            anchor="w",
            pady=(18, 0)
        )

        # -------------------------
        # Subtitle
        # -------------------------

        self.subtitle = ctk.CTkLabel(
            self.container,
            text="",
            font=SMALL_FONT,
            text_color=SUCCESS
        )

        self.subtitle.pack(
            anchor="w",
            pady=(8, 0)
        )

    # ---------------------------------------------------
    # Hover Effects
    # ---------------------------------------------------

    def bind_events(self):

        widgets = [
            self,
            self.container,
            self.title,
            self.value,
            self.subtitle,
            self.icon_box,
            self.icon,
        ]

        for widget in widgets:
            widget.bind("<Enter>", self.on_enter)
            widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):

        self.configure(
            fg_color=self.hover_color
        )

    def on_leave(self, event=None):

        self.configure(
            fg_color=self.default_color
        )

    # ---------------------------------------------------
    # Public Methods
    # ---------------------------------------------------

    def update_value(self, value):

        self.value.configure(text=value)

    def update_subtitle(
        self,
        subtitle,
        color=SUCCESS
    ):

        self.subtitle.configure(
            text=subtitle,
            text_color=color
        )

    def update_title(self, title):

        self.title.configure(text=title)

    def update_icon(
        self,
        icon,
        color=None
    ):

        self.icon.configure(text=icon)

        if color:
            self.icon_box.configure(
                fg_color=color
            )

    def update_all(
        self,
        title,
        value,
        subtitle,
        icon=None,
        accent=None
    ):

        self.update_title(title)
        self.update_value(value)
        self.update_subtitle(subtitle)

        if icon:
            self.icon.configure(text=icon)

        if accent:
            self.icon_box.configure(
                fg_color=accent
            )