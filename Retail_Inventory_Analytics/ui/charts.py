import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import to_rgba
from matplotlib.figure import Figure
from matplotlib.patches import Circle

from ui.theme import (
    BACKGROUND,
    BORDER,
    CARD,
    CYAN,
    DANGER,
    PRIMARY,
    PURPLE,
    SUCCESS,
    TEXT,
    TEXT_LIGHT,
    WARNING,
)


class DashboardCharts(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color=BACKGROUND,
            corner_radius=0,
            height=430,
        )

        self.pack_propagate(False)

        self.figures = {}
        self.axes = {}
        self.canvases = {}
        self.animation_job = None
        self.animation_frames = 6

        self.create_layout()

    def create_layout(self):
        ctk.CTkLabel(
            self,
            text="Analytics",
            font=("Segoe UI", 24, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=20, pady=(18, 8))

        charts_frame = ctk.CTkFrame(self, fg_color="transparent")
        charts_frame.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        for column in range(4):
            charts_frame.grid_columnconfigure(column, weight=1)
        charts_frame.grid_rowconfigure(0, weight=1, minsize=320)

        self.create_chart_frame(charts_frame, "Inventory Value by Category").grid(
            row=0, column=0, padx=10, pady=10, sticky="nsew"
        )
        self.create_chart_frame(charts_frame, "Stock Distribution").grid(
            row=0, column=1, padx=10, pady=10, sticky="nsew"
        )
        self.create_chart_frame(charts_frame, "Products per Supplier").grid(
            row=0, column=2, padx=10, pady=10, sticky="nsew"
        )
        self.create_chart_frame(charts_frame, "Low Stock Products").grid(
            row=0, column=3, padx=10, pady=10, sticky="nsew"
        )

    def create_chart_frame(self, parent, title):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
        )

        title_frame = ctk.CTkFrame(card, fg_color="transparent", height=50)
        title_frame.pack(fill="x", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            title_frame,
            text=title,
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT,
        ).pack(side="left")

        figure = Figure(figsize=(3.9, 3.25), dpi=100)
        figure.patch.set_facecolor(self.theme_color(CARD))

        ax = figure.add_subplot(111)
        self.apply_axis_style(ax)

        canvas = FigureCanvasTkAgg(figure, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.figures[title] = figure
        self.axes[title] = ax
        self.canvases[title] = canvas

        return card

    def theme_color(self, color):
        if isinstance(color, tuple):
            return color[1] if ctk.get_appearance_mode() == "Dark" else color[0]
        return color

    def apply_axis_style(self, ax):
        card = self.theme_color(CARD)
        border = self.theme_color(BORDER)
        text_light = self.theme_color(TEXT_LIGHT)

        ax.set_facecolor(card)
        ax.grid(axis="y", color=border, linewidth=0.8, linestyle="--")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(border)
        ax.spines["bottom"].set_color(border)
        ax.tick_params(colors=text_light, labelsize=10)

    def shorten(self, value, length=12):
        value = str(value)
        return value if len(value) <= length else f"{value[: length - 1]}."

    def draw_canvas(self, title):
        self.figures[title].patch.set_facecolor(self.theme_color(CARD))
        self.figures[title].tight_layout(pad=1.15)
        self.canvases[title].draw()

    def update_dashboard(self, dataframe, animated=True):
        if dataframe.empty:
            self.draw_empty_state()
            return

        if self.animation_job:
            self.after_cancel(self.animation_job)
            self.animation_job = None

        if animated:
            self.animate_dashboard(dataframe)
            return

        self.draw_dashboard(dataframe, 1)

    def draw_empty_state(self):
        if self.animation_job:
            self.after_cancel(self.animation_job)
            self.animation_job = None

        for title, ax in self.axes.items():
            ax.clear()
            self.apply_axis_style(ax)
            ax.text(
                0.5,
                0.5,
                "No matching data",
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                color=self.theme_color(TEXT_LIGHT),
                transform=ax.transAxes,
            )
            ax.set_xticks([])
            ax.set_yticks([])
            self.draw_canvas(title)

    def animate_dashboard(self, dataframe):
        self.draw_loading_state()

        def step(frame):
            progress = frame / self.animation_frames
            eased = 1 - (1 - progress) ** 3
            self.draw_dashboard(dataframe, eased)

            if frame < self.animation_frames:
                self.animation_job = self.after(16, lambda: step(frame + 1))
            else:
                self.animation_job = None

        self.animation_job = self.after(1, lambda: step(1))

    def draw_loading_state(self):
        for title, ax in self.axes.items():
            ax.clear()
            self.apply_axis_style(ax)
            ax.text(
                0.5,
                0.5,
                "Loading...",
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                color=self.theme_color(TEXT_LIGHT),
                transform=ax.transAxes,
            )
            ax.set_xticks([])
            ax.set_yticks([])
            self.draw_canvas(title)
        self.update_idletasks()

    def draw_dashboard(self, dataframe, progress=1):
        self.plot_inventory_value(dataframe, progress)
        self.plot_stock_distribution(dataframe, progress)
        self.plot_supplier_products(dataframe, progress)
        self.plot_low_stock(dataframe, progress)
        self.update_idletasks()

    def plot_inventory_value(self, dataframe, progress=1):
        ax = self.axes["Inventory Value by Category"]
        ax.clear()

        values = (
            dataframe.assign(Value=dataframe["Stock"] * dataframe["Price"])
            .groupby("Category")["Value"]
            .sum()
            .sort_values(ascending=False)
        )
        if values.empty or values.max() <= 0:
            self.draw_empty_chart(ax, "No inventory value")
            self.draw_canvas("Inventory Value by Category")
            return

        labels = [self.shorten(category, 11) for category in values.index]

        colors = [PRIMARY, SUCCESS, WARNING, PURPLE, DANGER, CYAN]
        bars = ax.bar(
            labels,
            (values * progress).values.tolist(),
            color=colors[: len(values)],
            edgecolor="none",
            width=0.6,
        )

        for index, bar in enumerate(bars[:3]):
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{values.values[index] / 100000:.1f}L",
                ha="center",
                va="bottom",
                fontsize=8,
                color=self.theme_color(TEXT),
                fontweight="bold",
            )

        self.apply_axis_style(ax)
        ax.set_ylabel("Value", fontsize=9, color=self.theme_color(TEXT_LIGHT))
        ax.tick_params(axis="x", rotation=35, labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        ax.tick_params(axis="y", labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        ax.yaxis.set_major_formatter(lambda value, pos: f"{value / 100000:.0f}L")
        ax.set_ylim(0, values.max() * 1.22)
        ax.margins(y=0.18)
        self.draw_canvas("Inventory Value by Category")

    def plot_stock_distribution(self, dataframe, progress=1):
        ax = self.axes["Stock Distribution"]
        ax.clear()

        stock = dataframe.groupby("Category")["Stock"].sum().sort_values(ascending=False)
        stock = stock[stock > 0]
        if stock.empty:
            self.draw_empty_chart(ax, "No stock available")
            self.draw_canvas("Stock Distribution")
            return

        colors = [PRIMARY, SUCCESS, WARNING, PURPLE, DANGER, CYAN, "#14B8A6", "#F97316"]
        alpha = max(0.18, progress)
        rgba_colors = [to_rgba(color, alpha) for color in colors[: len(stock)]]

        wedges, texts, autotexts = ax.pie(
            stock.values,
            labels=None,
            colors=rgba_colors,
            startangle=90,
            autopct=(lambda pct: f"{pct:.1f}%" if progress > 0.75 else ""),
            pctdistance=1.12,
            wedgeprops={"width": 0.45, "edgecolor": "white"},
        )

        ax.add_artist(Circle((0, 0), 0.55, color=self.theme_color(CARD)))
        ax.legend(
            wedges,
            [self.shorten(category, 12) for category in stock.index],
            loc="lower center",
            bbox_to_anchor=(0.5, -0.18),
            fontsize=7,
            ncol=2,
            frameon=False,
        )

        for text in texts:
            text.set_visible(False)
        for auto in autotexts:
            auto.set_color(self.theme_color(TEXT))
            auto.set_fontsize(8)
            auto.set_weight("bold")

        for legend_text in ax.get_legend().get_texts():
            legend_text.set_color(self.theme_color(TEXT_LIGHT))

        ax.set_facecolor(self.theme_color(CARD))
        ax.set_aspect("equal")
        self.draw_canvas("Stock Distribution")

    def plot_supplier_products(self, dataframe, progress=1):
        ax = self.axes["Products per Supplier"]
        ax.clear()

        suppliers = dataframe.groupby("Supplier").size().sort_values(ascending=False).head(8)
        if suppliers.empty:
            self.draw_empty_chart(ax, "No supplier data")
            self.draw_canvas("Products per Supplier")
            return

        labels = [self.shorten(supplier, 9) for supplier in suppliers.index]
        point_count = max(1, round(len(labels) * progress))
        x_positions = list(range(len(labels)))
        visible_x = x_positions[:point_count]
        visible_values = suppliers.values[:point_count]

        ax.plot(
            visible_x,
            visible_values,
            linewidth=3,
            color=PRIMARY,
            marker="o",
            markersize=8,
            markerfacecolor=self.theme_color(CARD),
            markeredgewidth=2,
        )
        ax.fill_between(visible_x, visible_values, alpha=0.15, color=PRIMARY)

        for x_value, y_value in zip(visible_x, visible_values):
            ax.text(
                x_value,
                y_value + 0.2,
                str(y_value),
                ha="center",
                fontsize=8,
                fontweight="bold",
                color=self.theme_color(TEXT),
            )

        self.apply_axis_style(ax)
        ax.set_xticks(x_positions)
        ax.set_xticklabels(labels)
        ax.tick_params(axis="x", rotation=35, labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        ax.tick_params(axis="y", labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        ax.set_ylim(0, max(suppliers.values) + 1.2)
        ax.set_xlim(-0.5, len(labels) - 0.5)
        self.draw_canvas("Products per Supplier")

    def plot_low_stock(self, dataframe, progress=1):
        ax = self.axes["Low Stock Products"]
        ax.clear()

        low_stock = dataframe[dataframe["Stock"] <= dataframe["Reorder Level"]]
        if low_stock.empty:
            ax.text(
                0.5,
                0.5,
                "No low-stock products",
                ha="center",
                va="center",
                fontsize=16,
                color=SUCCESS,
                transform=ax.transAxes,
            )
        else:
            low_stock = low_stock.sort_values("Stock").head(6)
            bars = ax.barh(
                [self.shorten(name, 14) for name in low_stock["Product Name"]],
                low_stock["Stock"] * progress,
                color=DANGER,
                edgecolor="none",
                height=0.55,
            )

            final_values = low_stock["Stock"].tolist()
            for index, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(
                    width + 0.3,
                    bar.get_y() + bar.get_height() / 2,
                    str(int(final_values[index])),
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color=self.theme_color(TEXT),
                )

        self.apply_axis_style(ax)
        ax.grid(axis="x", color=self.theme_color(BORDER), linewidth=0.8, linestyle="--")
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="x", labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        ax.tick_params(axis="y", labelsize=8, colors=self.theme_color(TEXT_LIGHT))
        if not low_stock.empty:
            ax.set_xlim(0, low_stock["Stock"].max() * 1.28)
        ax.margins(x=0.15)
        self.draw_canvas("Low Stock Products")

    def draw_empty_chart(self, ax, message):
        ax.clear()
        self.apply_axis_style(ax)
        ax.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            color=self.theme_color(TEXT_LIGHT),
            transform=ax.transAxes,
        )
        ax.set_xticks([])
        ax.set_yticks([])
