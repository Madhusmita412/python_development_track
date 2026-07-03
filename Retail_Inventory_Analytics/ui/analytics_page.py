import customtkinter as ctk

from ui.charts import DashboardCharts
from ui.dashboard_summary import SummaryCard
from ui.theme import BACKGROUND, PRIMARY, PURPLE, SUCCESS, TEXT, TEXT_LIGHT, WARNING


class AnalyticsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BACKGROUND)
        self.summary_cards = []
        self.create_page()

    def create_page(self):
        ctk.CTkLabel(
            self,
            text="Analytics",
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=25, pady=(24, 6))

        ctk.CTkLabel(
            self,
            text="Category value, stock distribution, supplier coverage, and reorder risk.",
            font=("Segoe UI", 15),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", padx=25, pady=(0, 18))

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=19, pady=(0, 12))

        for icon, title, color in [
            ("Rs", "Inventory Value", SUCCESS),
            ("#", "Products", PRIMARY),
            ("!", "Low Stock", WARNING),
            ("S", "Suppliers", PURPLE),
        ]:
            card = SummaryCard(cards, icon, title, color)
            card.pack(side="left", expand=True, fill="x", padx=6)
            self.summary_cards.append(card)

        self.charts = DashboardCharts(self)
        self.charts.pack(fill="both", expand=True, padx=15, pady=(0, 18))

    def update_dashboard(self, dataframe):
        if dataframe.empty:
            return

        revenue = (dataframe["Stock"] * dataframe["Price"]).sum()
        low_stock = len(dataframe[dataframe["Stock"] <= dataframe["Reorder Level"]])
        suppliers = dataframe["Supplier"].nunique()

        values = [
            (f"Rs. {revenue:,.0f}", "Total stock value", SUCCESS),
            (str(len(dataframe)), "Inventory records", PRIMARY),
            (str(low_stock), "Needs attention", WARNING),
            (str(suppliers), "Active suppliers", PURPLE),
        ]

        for card, (value, subtitle, color) in zip(self.summary_cards, values):
            card.update_value(value)
            card.update_subtitle(subtitle, color)

        self.charts.update_dashboard(dataframe)
