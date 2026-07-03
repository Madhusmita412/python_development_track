import customtkinter as ctk

from ui.theme import BORDER, CARD, PRIMARY, SUCCESS, TEXT, TEXT_LIGHT, WARNING


class Toolbar(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(
            parent,
            height=72,
            corner_radius=8,
            fg_color=CARD,
            border_width=1,
            border_color=BORDER,
        )

        self.pack_propagate(False)
        self.create_toolbar()

    def create_toolbar(self):
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.pack(side="left", fill="x", expand=True, padx=16, pady=14)

        self.search = ctk.CTkEntry(
            left_frame,
            width=280,
            height=40,
            placeholder_text="Search product, category, supplier...",
            border_color=BORDER,
            text_color=TEXT,
            placeholder_text_color=TEXT_LIGHT,
        )
        self.search.pack(side="left", padx=(0, 12))

        self.category = ctk.CTkOptionMenu(
            left_frame,
            values=[
                "All Categories",
                "Electronics",
                "Accessories",
                "Office",
                "Furniture",
                "Networking",
                "Storage",
                "Components",
            ],
            width=170,
            height=40,
            fg_color=CARD,
            button_color="#EEF4FF",
            button_hover_color="#DBEAFE",
            text_color=TEXT,
            dropdown_fg_color=CARD,
        )
        self.category.set("All Categories")
        self.category.pack(side="left", padx=8)

        self.status = ctk.CTkOptionMenu(
            left_frame,
            values=["All Status", "In Stock", "Low Stock", "Out of Stock"],
            width=150,
            height=40,
            fg_color=CARD,
            button_color="#EEF4FF",
            button_hover_color="#DBEAFE",
            text_color=TEXT,
            dropdown_fg_color=CARD,
        )
        self.status.set("All Status")
        self.status.pack(side="left", padx=8)

        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.pack(side="right", padx=16, pady=14)

        self.refresh_btn = self.create_button(right_frame, "Refresh", "#F3F7FC", "#E5EEF8", "#1E3A5F")
        self.refresh_btn.pack(side="right", padx=5)

        self.export_btn = self.create_button(right_frame, "Export", WARNING, "#D97706", "white")
        self.export_btn.pack(side="right", padx=5)

        self.analyze_btn = self.create_button(right_frame, "Analyze", SUCCESS, "#059669", "white")
        self.analyze_btn.pack(side="right", padx=5)

        self.clean_btn = self.create_button(right_frame, "Clean", "#EF4444", "#DC2626", "white")
        self.clean_btn.pack(side="right", padx=5)

        self.upload_btn = self.create_button(right_frame, "Upload CSV", PRIMARY, "#1D4ED8", "white", width=120)
        self.upload_btn.pack(side="right", padx=5)

    def create_button(self, parent, text, color, hover, text_color, width=100):
        return ctk.CTkButton(
            parent,
            text=text,
            width=width,
            height=40,
            corner_radius=8,
            fg_color=color,
            hover_color=hover,
            text_color=text_color,
            font=("Segoe UI", 13, "bold"),
        )
