from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT_DIR / "data" / "raw" / "vietnam_retail_fpa_raw.csv"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
PROCESSED_FILE = PROCESSED_DIR / "vietnam_retail_fpa_processed.csv"

REQUIRED_COLUMNS = [
    "month",
    "year",
    "business_line",
    "region",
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
]


def load_raw_data() -> pd.DataFrame:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw file not found: {RAW_FILE}. Run scripts/generate_sample_data.py first."
        )
    return pd.read_csv(RAW_FILE)


def validate_columns(df: pd.DataFrame) -> None:
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    validate_columns(df)
    cleaned = df.copy()
    cleaned["month"] = pd.to_datetime(cleaned["month"], format="%Y-%m")
    cleaned["year"] = cleaned["month"].dt.year

    numeric_columns = [col for col in REQUIRED_COLUMNS if col not in ["month", "business_line", "region"]]
    for col in numeric_columns:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    if cleaned[numeric_columns].isna().any().any():
        bad_columns = cleaned[numeric_columns].columns[cleaned[numeric_columns].isna().any()].tolist()
        raise ValueError(f"Numeric conversion produced nulls in: {bad_columns}")

    cleaned = cleaned.sort_values(["month", "business_line", "region"]).reset_index(drop=True)

    # Recalculate core financial statement lines to remove rounding drift from generation.
    cleaned["gross_profit_actual"] = cleaned["revenue_actual"] - cleaned["cogs_actual"]
    cleaned["gross_profit_budget"] = cleaned["revenue_budget"] - cleaned["cogs_budget"]
    cleaned["ebitda_actual"] = cleaned["gross_profit_actual"] - cleaned["opex_actual"]
    cleaned["ebitda_budget"] = cleaned["gross_profit_budget"] - cleaned["opex_budget"]
    cleaned["working_capital"] = (
        cleaned["accounts_receivable"] + cleaned["inventory"] - cleaned["accounts_payable"]
    )

    return cleaned


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = clean_data(load_raw_data())
    cleaned.to_csv(PROCESSED_FILE, index=False)
    print("Saved processed dataset: data/processed/vietnam_retail_fpa_processed.csv")
    print(f"Rows: {len(cleaned):,} | Columns: {len(cleaned.columns):,}")


if __name__ == "__main__":
    main()
