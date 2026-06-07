from pathlib import Path
from textwrap import wrap

import pandas as pd
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT_DIR = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT_DIR / "outputs" / "tables"
ASSET_DIR = ROOT_DIR / "assets"

CANVAS = (1600, 900)
SCALE = 2

COLORS = {
    "paper": "#F7F8F6",
    "paper_alt": "#FFFFFF",
    "ink": "#111827",
    "muted": "#667085",
    "soft": "#E6E8EC",
    "panel": "#17202C",
    "panel_2": "#202B38",
    "green": "#1F5B50",
    "blue": "#315F7D",
    "red": "#A95045",
    "gold": "#B58A45",
}


def font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    candidates = {
        "regular": [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ],
        "semibold": [
            "C:/Windows/Fonts/seguisb.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ],
        "bold": [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ],
    }
    for path in candidates[weight]:
        if Path(path).exists():
            return ImageFont.truetype(path, size * SCALE)
    return ImageFont.load_default()


def scaled_box(box: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    return tuple(value * SCALE for value in box)


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    size: int,
    fill: str,
    weight: str = "regular",
    spacing: int = 4,
    max_width: int | None = None,
) -> None:
    x, y = xy[0] * SCALE, xy[1] * SCALE
    selected_font = font(size, weight)
    if max_width is None:
        draw.text((x, y), text, font=selected_font, fill=fill, spacing=spacing * SCALE)
        return

    avg_chars = max(18, int(max_width / (size * 0.54)))
    lines = wrap(text, width=avg_chars)
    draw.multiline_text(
        (x, y),
        "\n".join(lines),
        font=selected_font,
        fill=fill,
        spacing=spacing * SCALE,
    )


def rounded_rect(
    image: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: str,
    outline: str | None = None,
    width: int = 1,
    shadow: bool = False,
) -> None:
    draw = ImageDraw.Draw(image)
    sbox = scaled_box(box)
    if shadow:
        shadow_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_layer)
        offset = 10 * SCALE
        shadow_draw.rounded_rectangle(
            (sbox[0] + offset, sbox[1] + offset, sbox[2] + offset, sbox[3] + offset),
            radius=radius * SCALE,
            fill=(17, 24, 39, 28),
        )
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(14 * SCALE))
        image.alpha_composite(shadow_layer)
    draw.rounded_rectangle(
        sbox,
        radius=radius * SCALE,
        fill=fill,
        outline=outline,
        width=width * SCALE,
    )


def line(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], fill: str, width: int = 1) -> None:
    draw.line(tuple(value * SCALE for value in xy), fill=fill, width=width * SCALE)


def load_metrics() -> dict[str, float | pd.DataFrame]:
    monthly_path = TABLE_DIR / "monthly_summary.csv"
    if not monthly_path.exists():
        raise FileNotFoundError("Run scripts/fpa_analysis.py before creating the preview image.")

    monthly = pd.read_csv(monthly_path, parse_dates=["month"])
    revenue_actual = monthly["revenue_actual"].sum()
    revenue_budget = monthly["revenue_budget"].sum()
    return {
        "monthly": monthly,
        "revenue_actual": revenue_actual,
        "revenue_variance": revenue_actual / revenue_budget - 1,
        "gross_margin": monthly["gross_profit_actual"].sum() / revenue_actual,
        "ebitda_margin": monthly["ebitda_actual"].sum() / revenue_actual,
        "free_cash_flow": monthly["free_cash_flow"].sum(),
        "working_capital": monthly.sort_values("month").iloc[-1]["working_capital"],
    }


def vnd_bn(value: float) -> str:
    return f"VND {value / 1_000_000_000:,.0f}bn"


def pct(value: float) -> str:
    sign = "+" if value > 0 else ""
    return f"{sign}{value * 100:.1f}%"


def draw_tag(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, color: str) -> None:
    draw.rounded_rectangle(scaled_box(box), radius=16 * SCALE, fill=color)
    draw_text(draw, (box[0] + 18, box[1] + 8), text, 15, "#FFFFFF", "semibold")


def draw_kpi(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, value: str, accent: str) -> None:
    x1, y1, x2, _ = box
    draw_text(draw, (x1, y1), label.upper(), 13, COLORS["muted"], "semibold")
    draw_text(draw, (x1, y1 + 26), value, 31, COLORS["ink"], "bold")
    line(draw, (x1, y1 + 78, x2, y1 + 78), accent, 3)


def draw_panel_kpi(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    label: str,
    value: str,
    accent: str,
    caption: str | None = None,
) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(
        scaled_box(box),
        radius=18 * SCALE,
        fill=COLORS["panel_2"],
        outline="#2E3A48",
        width=1 * SCALE,
    )
    draw_text(draw, (x1 + 22, y1 + 20), label.upper(), 12, "#9AA6B2", "semibold")
    draw_text(draw, (x1 + 22, y1 + 44), value, 27, "#FFFFFF", "bold")
    if caption:
        draw_text(draw, (x1 + 250, y1 + 50), caption, 16, "#C5CFD9", "semibold")
    line(draw, (x1 + 22, y2 - 12, x2 - 22, y2 - 12), accent, 3)


def draw_sparkline(
    draw: ImageDraw.ImageDraw,
    monthly: pd.DataFrame,
    box: tuple[int, int, int, int],
    actual_color: str,
    budget_color: str,
    dark: bool = False,
) -> None:
    x1, y1, x2, y2 = box
    actual = monthly["revenue_actual"].to_list()
    budget = monthly["revenue_budget"].to_list()
    values = actual + budget
    min_v, max_v = min(values), max(values)
    pad = (max_v - min_v) * 0.08
    min_v -= pad
    max_v += pad

    for idx in range(4):
        y = y1 + int((idx + 1) * (y2 - y1) / 5)
        line(draw, (x1, y, x2, y), "#304050" if dark else "#E1E5EA", 1)

    def points(series: list[float]) -> list[tuple[int, int]]:
        result = []
        for i, value in enumerate(series):
            x = x1 + int(i * (x2 - x1) / (len(series) - 1))
            y = y2 - int((value - min_v) * (y2 - y1) / (max_v - min_v))
            result.append((x * SCALE, y * SCALE))
        return result

    draw.line(points(budget), fill=budget_color, width=4 * SCALE, joint="curve")
    draw.line(points(actual), fill=actual_color, width=5 * SCALE, joint="curve")
    draw_text(draw, (x1, y1 - 34), "Revenue Actual vs Budget", 16, "#DDE5EE" if dark else COLORS["ink"], "semibold")
    draw_text(draw, (x1, y2 + 14), "Actual", 12, actual_color, "semibold")
    draw_text(draw, (x1 + 78, y2 + 14), "Budget", 12, budget_color, "semibold")


def create_v1(metrics: dict[str, float | pd.DataFrame]) -> Image.Image:
    image = Image.new("RGBA", (CANVAS[0] * SCALE, CANVAS[1] * SCALE), COLORS["paper"])
    draw = ImageDraw.Draw(image)
    monthly = metrics["monthly"]

    draw.rectangle(scaled_box((0, 0, 1600, 900)), fill=COLORS["paper"])
    line(draw, (104, 84, 296, 84), COLORS["green"], 5)
    draw_tag(draw, (104, 108, 320, 152), "FP&A Portfolio Project", COLORS["green"])

    draw_text(draw, (104, 184), "Vietnam Retail\nFP&A Dashboard", 64, COLORS["ink"], "bold", spacing=8)
    draw_text(
        draw,
        (108, 344),
        "Budget vs Actual | Margin Quality | EBITDA Pressure | Working Capital Risk",
        24,
        COLORS["muted"],
        "regular",
    )

    rounded_rect(image, (104, 424, 780, 590), 26, "#FFFFFF", "#E1E5EA", shadow=True)
    draw_text(draw, (140, 456), "BUSINESS QUESTION", 13, COLORS["green"], "bold")
    draw_text(
        draw,
        (140, 486),
        "How can a Vietnam retail company sustain growth while protecting margin quality and cash flow?",
        27,
        COLORS["ink"],
        "semibold",
        max_width=560,
    )

    draw_sparkline(
        draw,
        monthly,
        (900, 132, 1460, 328),
        actual_color=COLORS["green"],
        budget_color="#AAB3BE",
        dark=False,
    )

    kpis = [
        ("Revenue Actual", vnd_bn(metrics["revenue_actual"]), COLORS["green"]),
        ("Revenue Variance", pct(metrics["revenue_variance"]), COLORS["green"]),
        ("Gross Margin", pct(metrics["gross_margin"]).replace("+", ""), COLORS["red"]),
        ("EBITDA Margin", pct(metrics["ebitda_margin"]).replace("+", ""), COLORS["red"]),
        ("Working Capital", vnd_bn(metrics["working_capital"]), COLORS["blue"]),
        ("Free Cash Flow", vnd_bn(metrics["free_cash_flow"]), COLORS["blue"]),
    ]
    positions = [(900, 410, 1130, 512), (1210, 410, 1440, 512), (900, 552, 1130, 654), (1210, 552, 1440, 654)]
    for box, (label, value, accent) in zip(positions, kpis[:4]):
        draw_kpi(draw, box, label, value, accent)

    insight_boxes = [(104, 704, 520, 818), (592, 704, 1008, 818), (1080, 704, 1496, 818)]
    insights = [
        ("01", "Revenue exceeded budget, but growth quality weakened."),
        ("02", "Consumer Electronics drove scale but diluted margin and absorbed cash."),
        ("03", "Margin discipline, inventory control, and selective expansion are the top priorities."),
    ]
    for box, (num, text) in zip(insight_boxes, insights):
        rounded_rect(image, box, 22, "#FFFFFF", "#E1E5EA")
        draw_text(draw, (box[0] + 26, box[1] + 24), num, 18, COLORS["green"], "bold")
        draw_text(draw, (box[0] + 76, box[1] + 22), text, 20, COLORS["ink"], "semibold", max_width=300)

    return image.resize(CANVAS, Image.Resampling.LANCZOS).convert("RGB")


def create_v2(metrics: dict[str, float | pd.DataFrame]) -> Image.Image:
    image = Image.new("RGBA", (CANVAS[0] * SCALE, CANVAS[1] * SCALE), COLORS["paper"])
    draw = ImageDraw.Draw(image)
    monthly = metrics["monthly"]

    draw.rectangle(scaled_box((0, 0, 1600, 900)), fill=COLORS["paper"])
    draw.polygon(
        [(1010 * SCALE, 0), (1600 * SCALE, 0), (1600 * SCALE, 900 * SCALE), (910 * SCALE, 900 * SCALE)],
        fill=COLORS["panel"],
    )
    draw.rectangle(scaled_box((0, 0, 1600, 16)), fill=COLORS["green"])
    draw_tag(draw, (100, 86, 324, 130), "Finance-First Portfolio", COLORS["green"])

    draw_text(draw, (100, 170), "Vietnam Retail\nFP&A Dashboard", 68, COLORS["ink"], "bold", spacing=4)
    draw_text(
        draw,
        (104, 336),
        "Budget vs Actual | Margin Quality | EBITDA Pressure | Working Capital Risk",
        24,
        COLORS["muted"],
    )
    line(draw, (104, 394, 704, 394), "#D3D8DF", 2)
    draw_text(draw, (104, 436), "EXECUTIVE QUESTION", 13, COLORS["green"], "bold")
    draw_text(
        draw,
        (104, 470),
        "How can a Vietnam retail company sustain growth while protecting margin quality and cash flow?",
        31,
        COLORS["ink"],
        "semibold",
        max_width=690,
    )
    draw_text(
        draw,
        (104, 586),
        "A portfolio case study focused on translating growth, margin, working capital, and EBITDA variance into management decisions.",
        20,
        COLORS["muted"],
        max_width=660,
    )

    draw_sparkline(
        draw,
        monthly,
        (1060, 96, 1502, 260),
        actual_color="#7BC7B5",
        budget_color="#6F8193",
        dark=True,
    )

    panel_kpis = [
        ((1048, 330, 1238, 428), "Revenue Actual", vnd_bn(metrics["revenue_actual"]), "#7BC7B5", None),
        ((1282, 330, 1472, 428), "Revenue Variance", pct(metrics["revenue_variance"]), "#7BC7B5", None),
        ((1048, 458, 1238, 556), "Gross Margin", pct(metrics["gross_margin"]).replace("+", ""), "#D08A7D", None),
        ((1282, 458, 1472, 556), "EBITDA Margin", pct(metrics["ebitda_margin"]).replace("+", ""), "#D08A7D", None),
        (
            (1048, 586, 1472, 684),
            "Cash Focus",
            f"FCF {vnd_bn(metrics['free_cash_flow']).replace('VND ', '')}",
            "#8FB4D3",
            f"WC {vnd_bn(metrics['working_capital']).replace('VND ', '')}",
        ),
    ]
    for box, label, value, accent, caption in panel_kpis:
        draw_panel_kpi(draw, box, label, value, accent, caption)

    insight_y = 728
    insight_boxes = [(100, insight_y, 520, 838), (592, insight_y, 1012, 838), (1084, insight_y, 1504, 838)]
    insights = [
        ("01", "Revenue exceeded budget, but growth quality weakened."),
        ("02", "Consumer Electronics drove scale but diluted margin and absorbed cash."),
        ("03", "Margin discipline, inventory control, and selective expansion are the top priorities."),
    ]
    for box, (num, text) in zip(insight_boxes, insights):
        fill = "#FFFFFF" if box[0] < 1010 else COLORS["panel_2"]
        outline = "#E0E4EA" if box[0] < 1010 else "#344252"
        title_color = COLORS["green"] if box[0] < 1010 else "#7BC7B5"
        text_color = COLORS["ink"] if box[0] < 1010 else "#FFFFFF"
        rounded_rect(image, box, 22, fill, outline)
        draw_text(draw, (box[0] + 26, box[1] + 24), num, 17, title_color, "bold")
        draw_text(draw, (box[0] + 76, box[1] + 22), text, 19, text_color, "semibold", max_width=305)

    return image.resize(CANVAS, Image.Resampling.LANCZOS).convert("RGB")


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    metrics = load_metrics()
    v1 = create_v1(metrics)
    v2 = create_v2(metrics)
    v1.save(ASSET_DIR / "github_preview_v1.png", quality=95)
    v2.save(ASSET_DIR / "github_preview_v2.png", quality=95)
    v2.save(ASSET_DIR / "github_preview.png", quality=95)
    print("Saved preview images:")
    print("assets/github_preview_v1.png")
    print("assets/github_preview_v2.png")
    print("assets/github_preview.png")


if __name__ == "__main__":
    main()
