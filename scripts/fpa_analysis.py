from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
PROCESSED_FILE = ROOT_DIR / "data" / "processed" / "vietnam_retail_fpa_processed.csv"
CHART_DIR = ROOT_DIR / "outputs" / "charts"
TABLE_DIR = ROOT_DIR / "outputs" / "tables"
MEMO_DIR = ROOT_DIR / "outputs" / "memo"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.labelsize": 10,
        "legend.fontsize": 9,
        "figure.titlesize": 14,
    }
)

FINANCIAL_COLUMNS = [
    "revenue_actual",
    "revenue_budget",
    "cogs_actual",
    "cogs_budget",
    "gross_profit_actual",
    "gross_profit_budget",
    "opex_actual",
    "opex_budget",
    "ebitda_actual",
    "ebitda_budget",
    "inventory",
    "accounts_receivable",
    "accounts_payable",
    "operating_cash_flow",
    "capex",
    "free_cash_flow",
    "working_capital",
]


def ensure_directories() -> None:
    for path in [CHART_DIR, TABLE_DIR, MEMO_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def load_processed_data() -> pd.DataFrame:
    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            f"Processed file not found: {PROCESSED_FILE}. Run scripts/clean_data.py first."
        )
    df = pd.read_csv(PROCESSED_FILE, parse_dates=["month"])
    return df


def add_metrics(df: pd.DataFrame) -> pd.DataFrame:
    enriched = df.copy()
    enriched["revenue_variance"] = enriched["revenue_actual"] - enriched["revenue_budget"]
    enriched["revenue_variance_pct"] = enriched["revenue_variance"] / enriched["revenue_budget"]
    enriched["gross_margin_actual"] = enriched["gross_profit_actual"] / enriched["revenue_actual"]
    enriched["gross_margin_budget"] = enriched["gross_profit_budget"] / enriched["revenue_budget"]
    enriched["gross_margin_variance"] = enriched["gross_margin_actual"] - enriched["gross_margin_budget"]
    enriched["opex_ratio"] = enriched["opex_actual"] / enriched["revenue_actual"]
    enriched["ebitda_margin"] = enriched["ebitda_actual"] / enriched["revenue_actual"]
    enriched["ebitda_variance"] = enriched["ebitda_actual"] - enriched["ebitda_budget"]
    return enriched


def aggregate_with_metrics(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    grouped = df.groupby(group_cols, as_index=False)[FINANCIAL_COLUMNS].sum()
    grouped = add_metrics(grouped)

    grouped["dso_proxy"] = grouped["accounts_receivable"] / grouped["revenue_actual"] * 30
    grouped["dio_proxy"] = grouped["inventory"] / grouped["cogs_actual"] * 30
    grouped["dpo_proxy"] = grouped["accounts_payable"] / grouped["cogs_actual"] * 30
    grouped["cash_conversion_cycle_proxy"] = (
        grouped["dso_proxy"] + grouped["dio_proxy"] - grouped["dpo_proxy"]
    )
    return grouped


def create_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    monthly = aggregate_with_metrics(df, ["month"])
    monthly["revenue_growth_yoy"] = monthly["revenue_actual"].pct_change(12)

    business_line = aggregate_with_metrics(df, ["business_line"])
    business_line = add_revenue_growth_by_group(df, business_line, ["business_line"])
    region = aggregate_with_metrics(df, ["region"])
    region = add_revenue_growth_by_group(df, region, ["region"])
    variance = aggregate_with_metrics(df, ["year", "business_line", "region"])
    working_capital = aggregate_with_metrics(df, ["month"])[
        [
            "month",
            "accounts_receivable",
            "inventory",
            "accounts_payable",
            "working_capital",
            "dso_proxy",
            "dio_proxy",
            "dpo_proxy",
            "cash_conversion_cycle_proxy",
            "operating_cash_flow",
            "free_cash_flow",
        ]
    ]
    executive = create_executive_kpi_summary(monthly)
    action_plan = create_management_action_plan(business_line, region, monthly)

    tables = {
        "monthly_summary.csv": monthly,
        "business_line_summary.csv": business_line,
        "region_summary.csv": region,
        "variance_summary.csv": variance,
        "working_capital_summary.csv": working_capital,
        "executive_kpi_summary.csv": executive,
        "management_action_plan.csv": action_plan,
    }
    for filename, table in tables.items():
        table.to_csv(TABLE_DIR / filename, index=False)
    return tables


def add_revenue_growth_by_group(
    source_df: pd.DataFrame, summary_df: pd.DataFrame, group_cols: list[str]
) -> pd.DataFrame:
    annual = source_df.groupby(group_cols + ["year"], as_index=False)["revenue_actual"].sum()
    pivot = annual.pivot(index=group_cols, columns="year", values="revenue_actual").reset_index()
    pivot["revenue_growth_2025_vs_2024"] = pivot[2025] / pivot[2024] - 1
    growth_cols = group_cols + ["revenue_growth_2025_vs_2024"]
    return summary_df.merge(pivot[growth_cols], on=group_cols, how="left")


def create_executive_kpi_summary(monthly: pd.DataFrame) -> pd.DataFrame:
    revenue_actual = monthly["revenue_actual"].sum()
    revenue_budget = monthly["revenue_budget"].sum()
    gross_margin_actual = monthly["gross_profit_actual"].sum() / revenue_actual
    gross_margin_budget = monthly["gross_profit_budget"].sum() / revenue_budget
    ebitda_margin_actual = monthly["ebitda_actual"].sum() / revenue_actual
    ebitda_margin_budget = monthly["ebitda_budget"].sum() / revenue_budget
    opex_ratio_actual = monthly["opex_actual"].sum() / revenue_actual
    opex_ratio_budget = monthly["opex_budget"].sum() / revenue_budget
    revenue_2024 = monthly.loc[monthly["month"].dt.year == 2024, "revenue_actual"].sum()
    revenue_2025 = monthly.loc[monthly["month"].dt.year == 2025, "revenue_actual"].sum()
    ebitda_margin_2024 = (
        monthly.loc[monthly["month"].dt.year == 2024, "ebitda_actual"].sum() / revenue_2024
    )
    ebitda_margin_2025 = (
        monthly.loc[monthly["month"].dt.year == 2025, "ebitda_actual"].sum() / revenue_2025
    )

    rows = [
        ("Revenue actual", revenue_actual, revenue_budget, revenue_actual - revenue_budget, revenue_actual / revenue_budget - 1),
        ("Gross margin", gross_margin_actual, gross_margin_budget, gross_margin_actual - gross_margin_budget, None),
        ("OPEX ratio", opex_ratio_actual, opex_ratio_budget, opex_ratio_actual - opex_ratio_budget, None),
        ("EBITDA margin", ebitda_margin_actual, ebitda_margin_budget, ebitda_margin_actual - ebitda_margin_budget, None),
        ("EBITDA actual", monthly["ebitda_actual"].sum(), monthly["ebitda_budget"].sum(), monthly["ebitda_variance"].sum(), monthly["ebitda_actual"].sum() / monthly["ebitda_budget"].sum() - 1),
        ("Free cash flow", monthly["free_cash_flow"].sum(), None, None, None),
        ("Working capital ending", monthly["working_capital"].iloc[-1], None, None, None),
        ("Revenue growth 2025 vs 2024", revenue_2025 / revenue_2024 - 1, None, None, None),
        ("EBITDA margin change 2025 vs 2024", ebitda_margin_2025 - ebitda_margin_2024, None, None, None),
    ]
    return pd.DataFrame(
        rows,
        columns=["metric", "actual", "budget_or_prior", "variance", "variance_pct"],
    )


def create_management_action_plan(
    business_line: pd.DataFrame, region: pd.DataFrame, monthly: pd.DataFrame
) -> pd.DataFrame:
    margin_drag_line = business_line.sort_values("gross_margin_variance").iloc[0]
    highest_margin_line = business_line.sort_values("gross_margin_actual", ascending=False).iloc[0]
    weakest_region = region.sort_values("revenue_variance_pct").iloc[0]
    peak_wc = monthly.loc[monthly["working_capital"].idxmax()]
    min_fcf = monthly.loc[monthly["free_cash_flow"].idxmin()]

    rows = [
        {
            "priority": "P1",
            "issue": "Margin dilution",
            "evidence": f"{margin_drag_line['business_line']} gross margin was {pct(margin_drag_line['gross_margin_actual'])}, {bps(margin_drag_line['gross_margin_variance'])} vs budget.",
            "recommended_action": "Set promotion hurdle rates by category and require GMROI review before large campaign buys.",
            "owner": "Commercial Finance / Category",
            "decision_needed": "Approve margin floor and promo ROI thresholds.",
        },
        {
            "priority": "P1",
            "issue": "Inventory-led cash absorption",
            "evidence": f"Working capital peaked at {vnd_bn(peak_wc['working_capital'])} in {peak_wc['month'].strftime('%b %Y')}; FCF bottomed at {vnd_bn(min_fcf['free_cash_flow'])}.",
            "recommended_action": "Freeze low-velocity replenishment, review aged inventory weekly, and align open-to-buy with sell-through.",
            "owner": "Supply Chain / FP&A",
            "decision_needed": "Approve inventory reduction targets and category-level buying limits.",
        },
        {
            "priority": "P2",
            "issue": "Operating leverage pressure",
            "evidence": "2025 OPEX ratio increased versus 2024 while EBITDA margin declined.",
            "recommended_action": "Separate expansion OPEX from run-rate OPEX and gate new spend by payback milestones.",
            "owner": "FP&A / Operations",
            "decision_needed": "Confirm which expansion costs continue, pause, or require re-approval.",
        },
        {
            "priority": "P2",
            "issue": "Regional underperformance",
            "evidence": f"{weakest_region['region']} had the weakest revenue variance rate at {pct(weakest_region['revenue_variance_pct'])}.",
            "recommended_action": "Review store productivity, assortment gaps, local pricing, and logistics cost by region.",
            "owner": "Regional Operations",
            "decision_needed": "Decide whether to slow expansion or reset budget assumptions in the region.",
        },
        {
            "priority": "P3",
            "issue": "Portfolio mix opportunity",
            "evidence": f"{highest_margin_line['business_line']} delivered the highest gross margin at {pct(highest_margin_line['gross_margin_actual'])}.",
            "recommended_action": "Shift selective growth capital toward higher-margin, cash-efficient formats.",
            "owner": "Strategy / Finance",
            "decision_needed": "Approve capital allocation bias toward stronger margin quality.",
        },
    ]
    return pd.DataFrame(rows)


def money_billions(series: pd.Series) -> pd.Series:
    return series / 1_000_000_000


def save_chart(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()


def plot_monthly_revenue(monthly: pd.DataFrame) -> None:
    plt.figure(figsize=(11, 5.8))
    plt.plot(monthly["month"], money_billions(monthly["revenue_actual"]), label="Actual", linewidth=2.2)
    plt.plot(monthly["month"], money_billions(monthly["revenue_budget"]), label="Budget", linewidth=2.2)
    variance_pct = monthly["revenue_actual"].sum() / monthly["revenue_budget"].sum() - 1
    plt.title(f"Revenue Ahead of Budget by {pct(variance_pct)}, But Profit Quality Needs Review")
    plt.xlabel("Month")
    plt.ylabel("Revenue (VND bn)")
    plt.legend()
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "monthly_revenue_actual_vs_budget.png")


def plot_gross_margin_by_business_line(business_line: pd.DataFrame) -> None:
    sorted_df = business_line.sort_values("gross_margin_actual", ascending=False)
    x = range(len(sorted_df))
    width = 0.36
    plt.figure(figsize=(9, 5.5))
    plt.bar([i - width / 2 for i in x], sorted_df["gross_margin_actual"] * 100, width, label="Actual")
    plt.bar([i + width / 2 for i in x], sorted_df["gross_margin_budget"] * 100, width, label="Budget")
    plt.xticks(list(x), sorted_df["business_line"], rotation=15, ha="right")
    plt.title("Gross Margin Mix: Pharmacy Strong, Electronics Dilutive")
    plt.xlabel("Business Line")
    plt.ylabel("Gross Margin (%)")
    plt.legend()
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "gross_margin_by_business_line.png")


def plot_ebitda(monthly: pd.DataFrame) -> None:
    plt.figure(figsize=(11, 5.8))
    plt.plot(monthly["month"], money_billions(monthly["ebitda_actual"]), label="Actual", linewidth=2.2)
    plt.plot(monthly["month"], money_billions(monthly["ebitda_budget"]), label="Budget", linewidth=2.2)
    variance = monthly["ebitda_actual"].sum() - monthly["ebitda_budget"].sum()
    plt.title(f"EBITDA Below Plan by {vnd_bn(abs(variance))} Despite Revenue Growth")
    plt.xlabel("Month")
    plt.ylabel("EBITDA (VND bn)")
    plt.legend()
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "ebitda_actual_vs_budget.png")


def plot_opex_ratio(monthly: pd.DataFrame) -> None:
    plt.figure(figsize=(11, 5.8))
    plt.plot(monthly["month"], monthly["opex_ratio"] * 100, color="#8C4B2F", linewidth=2.2)
    plt.title("OPEX Ratio Expanded in 2025, Pressuring Operating Leverage")
    plt.xlabel("Month")
    plt.ylabel("OPEX / Revenue (%)")
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "opex_ratio_trend.png")


def plot_working_capital(monthly: pd.DataFrame) -> None:
    plt.figure(figsize=(11, 5.8))
    plt.plot(monthly["month"], money_billions(monthly["working_capital"]), color="#2F6B5F", linewidth=2.2)
    plt.title("Working Capital Buildup Signals Inventory-Led Cash Absorption")
    plt.xlabel("Month")
    plt.ylabel("Working Capital (VND bn)")
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "working_capital_trend.png")


def plot_free_cash_flow(monthly: pd.DataFrame) -> None:
    colors = ["#2F6B5F" if value >= 0 else "#B54A3A" for value in monthly["free_cash_flow"]]
    plt.figure(figsize=(11, 5.8))
    plt.bar(monthly["month"], money_billions(monthly["free_cash_flow"]), color=colors)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.title("Free Cash Flow Volatility Highlights Cash Conversion Risk")
    plt.xlabel("Month")
    plt.ylabel("Free Cash Flow (VND bn)")
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "free_cash_flow_trend.png")


def plot_revenue_variance_by_region(region: pd.DataFrame) -> None:
    sorted_df = region.sort_values("revenue_variance", ascending=False)
    colors = ["#2F6B5F" if value >= 0 else "#B54A3A" for value in sorted_df["revenue_variance"]]
    plt.figure(figsize=(8.5, 5.2))
    plt.bar(sorted_df["region"], money_billions(sorted_df["revenue_variance"]), color=colors)
    plt.title("Revenue Variance by Region: Urban Markets Outperform")
    plt.xlabel("Region")
    plt.ylabel("Actual - Budget Revenue (VND bn)")
    plt.grid(axis="y", alpha=0.25)
    save_chart(CHART_DIR / "revenue_variance_by_region.png")


def plot_business_line_matrix(business_line: pd.DataFrame) -> None:
    plt.figure(figsize=(9, 5.8))
    bubble_size = money_billions(business_line["revenue_actual"]) * 3.2
    plt.scatter(
        business_line["revenue_growth_proxy"] * 100,
        business_line["ebitda_margin"] * 100,
        s=bubble_size,
        alpha=0.70,
        color="#3E6F9E",
        edgecolor="black",
        linewidth=0.7,
    )
    for _, row in business_line.iterrows():
        plt.annotate(
            row["business_line"],
            (row["revenue_growth_proxy"] * 100, row["ebitda_margin"] * 100),
            xytext=(7, 5),
            textcoords="offset points",
        )
    plt.title("Business Line Matrix: Growth, EBITDA Margin, and Scale")
    plt.xlabel("Revenue Growth 2025 vs 2024 (%)")
    plt.ylabel("EBITDA Margin (%)")
    plt.grid(alpha=0.25)
    save_chart(CHART_DIR / "business_line_performance_matrix.png")


def add_business_line_growth(df: pd.DataFrame, business_line: pd.DataFrame) -> pd.DataFrame:
    if "revenue_growth_2025_vs_2024" in business_line.columns:
        enriched = business_line.copy()
        enriched["revenue_growth_proxy"] = enriched["revenue_growth_2025_vs_2024"]
        return enriched
    enriched = add_revenue_growth_by_group(df, business_line, ["business_line"])
    enriched["revenue_growth_proxy"] = enriched["revenue_growth_2025_vs_2024"]
    return enriched


def create_charts(tables: dict[str, pd.DataFrame], source_df: pd.DataFrame) -> None:
    monthly = tables["monthly_summary.csv"]
    business_line = add_business_line_growth(source_df, tables["business_line_summary.csv"])
    region = tables["region_summary.csv"]

    plot_monthly_revenue(monthly)
    plot_gross_margin_by_business_line(business_line)
    plot_ebitda(monthly)
    plot_opex_ratio(monthly)
    plot_working_capital(monthly)
    plot_free_cash_flow(monthly)
    plot_revenue_variance_by_region(region)
    plot_business_line_matrix(business_line)


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def bps(value: float) -> str:
    return f"{value * 10_000:,.0f} bps"


def vnd_bn(value: float) -> str:
    return f"VND {value / 1_000_000_000:,.1f}bn"


def create_management_memo(tables: dict[str, pd.DataFrame]) -> None:
    monthly = tables["monthly_summary.csv"]
    business_line = tables["business_line_summary.csv"].sort_values("revenue_actual", ascending=False)
    region = tables["region_summary.csv"].sort_values("revenue_variance")
    wc = tables["working_capital_summary.csv"]

    revenue_growth_2025 = (
        monthly.loc[monthly["month"].dt.year == 2025, "revenue_actual"].sum()
        / monthly.loc[monthly["month"].dt.year == 2024, "revenue_actual"].sum()
        - 1
    )
    gm_actual = monthly["gross_profit_actual"].sum() / monthly["revenue_actual"].sum()
    gm_budget = monthly["gross_profit_budget"].sum() / monthly["revenue_budget"].sum()
    ebitda_margin_actual = monthly["ebitda_actual"].sum() / monthly["revenue_actual"].sum()
    ebitda_margin_budget = monthly["ebitda_budget"].sum() / monthly["revenue_budget"].sum()
    revenue_variance = monthly["revenue_actual"].sum() - monthly["revenue_budget"].sum()
    revenue_variance_pct = monthly["revenue_actual"].sum() / monthly["revenue_budget"].sum() - 1
    gross_profit_variance = monthly["gross_profit_actual"].sum() - monthly["gross_profit_budget"].sum()
    ebitda_variance = monthly["ebitda_actual"].sum() - monthly["ebitda_budget"].sum()
    fcf_total = monthly["free_cash_flow"].sum()
    ending_wc = monthly.sort_values("month").iloc[-1]["working_capital"]
    opex_ratio_2024 = (
        monthly.loc[monthly["month"].dt.year == 2024, "opex_actual"].sum()
        / monthly.loc[monthly["month"].dt.year == 2024, "revenue_actual"].sum()
    )
    opex_ratio_2025 = (
        monthly.loc[monthly["month"].dt.year == 2025, "opex_actual"].sum()
        / monthly.loc[monthly["month"].dt.year == 2025, "revenue_actual"].sum()
    )
    peak_wc_row = wc.loc[wc["working_capital"].idxmax()]
    weakest_fcf_row = wc.loc[wc["free_cash_flow"].idxmin()]
    leading_line = business_line.iloc[0]
    margin_drag_line = business_line.sort_values("gross_margin_variance").iloc[0]
    cash_drag_line = business_line.sort_values("free_cash_flow").iloc[0]
    highest_margin_line = business_line.sort_values("gross_margin_actual", ascending=False).iloc[0]
    weakest_region = region.iloc[0]

    memo = f"""# Management Review Memo

## Executive Summary

The business delivered revenue growth but missed the quality-of-growth test. Actual revenue was {vnd_bn(monthly['revenue_actual'].sum())}, {vnd_bn(revenue_variance)} or {pct(revenue_variance_pct)} above budget, and 2025 revenue increased {pct(revenue_growth_2025)} versus 2024. However, gross profit was {vnd_bn(abs(gross_profit_variance))} below plan because actual gross margin finished at {pct(gm_actual)}, {bps(gm_actual - gm_budget)} versus budget. EBITDA was {vnd_bn(abs(ebitda_variance))} below budget, with actual EBITDA margin of {pct(ebitda_margin_actual)} versus {pct(ebitda_margin_budget)} planned.

The recommended management stance is selective expansion, not acceleration. Growth is available, but the current mix and cost structure are consuming margin and tying up cash. The next business review should focus on three decisions: whether to set category-level margin floors, how aggressively to reduce inventory exposure, and which regional expansion spending should continue.

## Revenue Performance

Revenue performance was positive at the headline level. {leading_line['business_line']} generated {vnd_bn(leading_line['revenue_actual'])}, making it the largest revenue contributor and the main driver of scale. The segment benefited from stronger ticket size, year-end demand, and promotion-led volume. HCMC produced the largest regional revenue pool, supported by urban demand density and stronger commercial execution.

The issue is that revenue variance is favorable while profit variance is unfavorable. This indicates that some growth was bought through discounting, lower-margin mix, or higher operating intensity. Regionally, {weakest_region['region']} was the weakest budget performer, with cumulative revenue variance of {vnd_bn(weakest_region['revenue_variance'])} and a variance rate of {pct(weakest_region['revenue_variance_pct'])}. Management should review store productivity, assortment availability, local pricing, and competitive intensity before approving further expansion in weaker locations.

## Margin Analysis

Gross margin is the central performance gap. The company planned for {pct(gm_budget)} gross margin but delivered {pct(gm_actual)}, a {bps(gm_actual - gm_budget)} shortfall. {margin_drag_line['business_line']} was the clearest margin drag, with actual gross margin of {pct(margin_drag_line['gross_margin_actual'])}, {bps(margin_drag_line['gross_margin_variance'])} versus budget. This is consistent with a high-volume retail category exposed to supplier pricing, markdowns, and promotion pressure.

Grocery remained low-margin and stable, serving more as a traffic and basket-frequency category than a profit engine. {highest_margin_line['business_line']} produced the best margin quality at {pct(highest_margin_line['gross_margin_actual'])}, but at smaller scale. This creates a portfolio allocation question: the company can keep Consumer Electronics as a growth engine, but it should not let that mix dominate without supplier funding, markdown control, and inventory-turn requirements.

## OPEX and EBITDA

OPEX discipline weakened in 2025. The actual OPEX ratio increased from {pct(opex_ratio_2024)} in 2024 to {pct(opex_ratio_2025)} in 2025, reflecting expansion costs, higher labor needs, rent, logistics, and support overhead. This pattern indicates operating leverage pressure: revenue increased, but the cost base scaled faster than expected.

EBITDA remained positive at {vnd_bn(monthly['ebitda_actual'].sum())}, but the company missed plan by {vnd_bn(abs(ebitda_variance))}. The miss came from two sides: gross margin compression and higher OPEX intensity. This is a classic FP&A warning sign because it means revenue growth is not creating operating leverage. Monthly reporting should separate run-rate OPEX from expansion OPEX so leadership can distinguish planned investment from recurring cost creep.

## Working Capital and Cash Flow

Working capital absorbed cash despite positive EBITDA. Ending working capital was {vnd_bn(ending_wc)}, and the peak balance occurred in {peak_wc_row['month'].strftime('%b %Y')} at {vnd_bn(peak_wc_row['working_capital'])}. Inventory was the primary driver, especially around pre-season stock builds and 2025 expansion months. Total free cash flow was {vnd_bn(fcf_total)}, but {cash_drag_line['business_line']} generated negative free cash flow of {vnd_bn(cash_drag_line['free_cash_flow'])}. The weakest free cash flow month was {weakest_fcf_row['month'].strftime('%b %Y')} at {vnd_bn(weakest_fcf_row['free_cash_flow'])}.

This is the most important cash implication: EBITDA can look acceptable while free cash flow weakens if inventory builds faster than sell-through. The cash conversion cycle proxy should be reviewed monthly, with particular attention to inventory days, aged stock, and supplier payment terms. For a retail company, liquidity risk often appears first in working capital rather than in the P&L.

## Key Risks

The first risk is margin dilution from over-reliance on lower-margin Consumer Electronics growth. The second risk is OPEX escalation becoming embedded before new stores or teams reach productivity targets. The third risk is inventory obsolescence, particularly in fast-cycle electronics. The fourth risk is regional underperformance, where weak sales against budget can combine with fixed costs to drag EBITDA. The fifth risk is decision bias toward revenue growth while cash conversion and margin quality deteriorate.

## Management Recommendations

1. Set category-level margin floors. Consumer Electronics promotions should require gross margin and inventory-turn hurdles before approval.

2. Tighten inventory governance. Link open-to-buy decisions to sell-through, aged stock, and regional demand. Reduce replenishment for slow-moving SKUs until inventory days normalize.

3. Gate expansion OPEX. Separate growth investment from recurring overhead and approve new spending only when store productivity and payback milestones are clear.

4. Review regional productivity. {weakest_region['region']} should be reviewed by store, category, and cost base before more capital is committed.

5. Add cash metrics to the management pack. EBITDA should be reviewed together with free cash flow, working capital, DIO proxy, and cash conversion cycle proxy so growth decisions reflect both profitability and liquidity.
"""
    (MEMO_DIR / "management_review_memo.md").write_text(memo, encoding="utf-8")


def main() -> None:
    ensure_directories()
    df = add_metrics(load_processed_data())
    tables = create_summary_tables(df)
    create_charts(tables, df)
    create_management_memo(tables)
    print("Saved tables to: outputs/tables")
    print("Saved charts to: outputs/charts")
    print("Saved memo to: outputs/memo/management_review_memo.md")


if __name__ == "__main__":
    main()
