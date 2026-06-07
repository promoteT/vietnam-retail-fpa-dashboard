from pathlib import Path

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"
DICTIONARY_DIR = ROOT_DIR / "data" / "dictionary"
RAW_FILE = RAW_DIR / "vietnam_retail_fpa_raw.csv"
DICTIONARY_FILE = DICTIONARY_DIR / "data_dictionary.csv"

BUSINESS_LINES = {
    "Consumer Electronics": {
        "base_revenue": 46_000_000_000,
        "gross_margin": 0.225,
        "opex_ratio": 0.132,
        "inventory_ratio": 0.35,
        "ar_ratio": 0.105,
        "ap_ratio": 0.205,
    },
    "Grocery": {
        "base_revenue": 33_000_000_000,
        "gross_margin": 0.178,
        "opex_ratio": 0.108,
        "inventory_ratio": 0.245,
        "ar_ratio": 0.055,
        "ap_ratio": 0.175,
    },
    "Pharmacy / Healthcare": {
        "base_revenue": 18_000_000_000,
        "gross_margin": 0.355,
        "opex_ratio": 0.165,
        "inventory_ratio": 0.30,
        "ar_ratio": 0.082,
        "ap_ratio": 0.145,
    },
}

REGIONS = {
    "HCMC": {"revenue_factor": 1.18, "opex_factor": 1.08, "performance_bias": 0.018},
    "Hanoi": {"revenue_factor": 1.00, "opex_factor": 1.00, "performance_bias": 0.003},
    "Central Vietnam": {"revenue_factor": 0.70, "opex_factor": 0.94, "performance_bias": -0.018},
}

SEASONALITY = {
    1: 1.10,
    2: 0.92,
    3: 0.98,
    4: 1.00,
    5: 1.02,
    6: 1.05,
    7: 1.04,
    8: 1.03,
    9: 1.00,
    10: 1.06,
    11: 1.16,
    12: 1.24,
}


def ensure_directories() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DICTIONARY_DIR.mkdir(parents=True, exist_ok=True)


def build_budget_revenue(base_revenue: float, region_factor: float, month_index: int, month: int) -> float:
    annual_growth = 0.012 * month_index
    return base_revenue * region_factor * SEASONALITY[month] * (1 + annual_growth)


def build_actual_adjustment(line: str, region: str, year: int, month: int, rng: np.random.Generator) -> float:
    macro_bias = 0.018 if year == 2025 else 0.006
    line_bias = {
        "Consumer Electronics": 0.025 if year == 2025 else 0.010,
        "Grocery": 0.002,
        "Pharmacy / Healthcare": 0.014,
    }[line]
    holiday_boost = 0.020 if month in [1, 11, 12] and line == "Consumer Electronics" else 0.0
    demand_noise = rng.normal(0, 0.018)
    return macro_bias + line_bias + REGIONS[region]["performance_bias"] + holiday_boost + demand_noise


def margin_adjustment(line: str, year: int, month: int, rng: np.random.Generator) -> float:
    pressure_2025 = -0.018 if year == 2025 else -0.004
    line_pressure = {
        "Consumer Electronics": -0.018,
        "Grocery": -0.004,
        "Pharmacy / Healthcare": 0.006,
    }[line]
    promo_pressure = -0.012 if month in [11, 12] and line == "Consumer Electronics" else 0.0
    supplier_noise = rng.normal(0, 0.006)
    return pressure_2025 + line_pressure + promo_pressure + supplier_noise


def expansion_opex_factor(year: int, month: int, line: str, region: str) -> float:
    factor = 1.0
    if year == 2025:
        factor += 0.065 + (month - 1) * 0.006
    if line == "Pharmacy / Healthcare" and year == 2025:
        factor += 0.025
    if region == "HCMC" and year == 2025:
        factor += 0.018
    return factor


def inventory_shock(year: int, month: int, line: str) -> float:
    if year == 2025 and month in [3, 4, 9, 10]:
        return 1.18 if line == "Consumer Electronics" else 1.10
    if month in [11, 12]:
        return 1.08
    return 1.0


def create_dataset() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
    records = []

    for month_index, month_start in enumerate(months):
        year = int(month_start.year)
        month = int(month_start.month)
        for line, line_cfg in BUSINESS_LINES.items():
            for region, region_cfg in REGIONS.items():
                revenue_budget = build_budget_revenue(
                    line_cfg["base_revenue"],
                    region_cfg["revenue_factor"],
                    month_index,
                    month,
                )
                revenue_actual = revenue_budget * (
                    1 + build_actual_adjustment(line, region, year, month, rng)
                )

                gross_margin_budget = line_cfg["gross_margin"]
                gross_margin_actual = max(
                    0.10,
                    gross_margin_budget + margin_adjustment(line, year, month, rng),
                )

                cogs_budget = revenue_budget * (1 - gross_margin_budget)
                gross_profit_budget = revenue_budget - cogs_budget
                cogs_actual = revenue_actual * (1 - gross_margin_actual)
                gross_profit_actual = revenue_actual - cogs_actual

                base_opex_ratio = line_cfg["opex_ratio"] * region_cfg["opex_factor"]
                opex_budget = revenue_budget * base_opex_ratio * (1.00 + 0.012 * month_index)
                opex_actual = (
                    revenue_actual
                    * base_opex_ratio
                    * expansion_opex_factor(year, month, line, region)
                    * (1 + rng.normal(0, 0.010))
                )

                ebitda_budget = gross_profit_budget - opex_budget
                ebitda_actual = gross_profit_actual - opex_actual

                inventory = (
                    cogs_actual
                    * line_cfg["inventory_ratio"]
                    * inventory_shock(year, month, line)
                    * (1 + rng.normal(0, 0.025))
                )
                accounts_receivable = revenue_actual * line_cfg["ar_ratio"] * (1 + rng.normal(0, 0.020))
                accounts_payable = cogs_actual * line_cfg["ap_ratio"] * (1 + rng.normal(0, 0.020))

                working_capital = accounts_receivable + inventory - accounts_payable
                maintenance_cash_tax_and_interest = revenue_actual * 0.012
                operating_cash_flow = (
                    ebitda_actual
                    - working_capital * 0.115
                    - maintenance_cash_tax_and_interest
                )

                capex = revenue_actual * (0.018 if year == 2024 else 0.026)
                if year == 2025 and region in ["HCMC", "Hanoi"]:
                    capex *= 1.12
                free_cash_flow = operating_cash_flow - capex

                records.append(
                    {
                        "month": month_start.strftime("%Y-%m"),
                        "year": year,
                        "business_line": line,
                        "region": region,
                        "revenue_actual": round(revenue_actual, 0),
                        "revenue_budget": round(revenue_budget, 0),
                        "cogs_actual": round(cogs_actual, 0),
                        "cogs_budget": round(cogs_budget, 0),
                        "gross_profit_actual": round(gross_profit_actual, 0),
                        "gross_profit_budget": round(gross_profit_budget, 0),
                        "opex_actual": round(opex_actual, 0),
                        "opex_budget": round(opex_budget, 0),
                        "ebitda_actual": round(ebitda_actual, 0),
                        "ebitda_budget": round(ebitda_budget, 0),
                        "inventory": round(inventory, 0),
                        "accounts_receivable": round(accounts_receivable, 0),
                        "accounts_payable": round(accounts_payable, 0),
                        "operating_cash_flow": round(operating_cash_flow, 0),
                        "capex": round(capex, 0),
                        "free_cash_flow": round(free_cash_flow, 0),
                    }
                )

    return pd.DataFrame(records)


def write_data_dictionary() -> None:
    rows = [
        ("month", "Monthly period in YYYY-MM format."),
        ("year", "Fiscal year."),
        ("business_line", "Retail business line."),
        ("region", "Operating region in Vietnam."),
        ("revenue_actual", "Actual monthly sales revenue in VND."),
        ("revenue_budget", "Budgeted monthly sales revenue in VND."),
        ("cogs_actual", "Actual cost of goods sold in VND."),
        ("cogs_budget", "Budgeted cost of goods sold in VND."),
        ("gross_profit_actual", "Actual revenue less actual COGS."),
        ("gross_profit_budget", "Budget revenue less budget COGS."),
        ("opex_actual", "Actual operating expenses in VND."),
        ("opex_budget", "Budgeted operating expenses in VND."),
        ("ebitda_actual", "Actual gross profit less actual OPEX."),
        ("ebitda_budget", "Budget gross profit less budget OPEX."),
        ("inventory", "Month-end inventory balance proxy in VND."),
        ("accounts_receivable", "Month-end accounts receivable proxy in VND."),
        ("accounts_payable", "Month-end accounts payable proxy in VND."),
        ("operating_cash_flow", "Operating cash flow proxy after working capital drag."),
        ("capex", "Capital expenditure proxy in VND."),
        ("free_cash_flow", "Operating cash flow less capex."),
    ]
    pd.DataFrame(rows, columns=["column", "description"]).to_csv(DICTIONARY_FILE, index=False)


def main() -> None:
    ensure_directories()
    df = create_dataset()
    df.to_csv(RAW_FILE, index=False)
    write_data_dictionary()
    print("Generated raw dataset: data/raw/vietnam_retail_fpa_raw.csv")
    print(f"Rows: {len(df):,} | Columns: {len(df.columns):,}")


if __name__ == "__main__":
    main()
