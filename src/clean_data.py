"""
Clean the raw sales table into one tidy row per product, with a log of every rule.

Rules, in order:
  1. Drop exact duplicate rows.
  2. Standardise product names (trim, collapse spaces, match case-insensitively
     to the product reference table).
  3. Convert units stored as text ("12,345") to numbers.
  4. Drop non-positive values (invalid entries).
  5. Pivot to one row per product. Where a product has no 2023 figure, carry
     forward its 2022 figure and flag it (units_2023_source = "carried forward").

Run:  python src/clean_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def clean(raw_sales: pd.DataFrame, products: pd.DataFrame):
    log = []
    df = raw_sales.copy()

    n = len(df)
    df = df.drop_duplicates()
    log.append(("Dropped exact duplicate rows", n - len(df)))

    lookup = {p.lower(): p for p in products["product"]}
    df["product"] = (df["product_name"].astype(str).str.strip()
                     .str.replace(r"\s+", " ", regex=True).str.lower().map(lookup))
    unmatched = int(df["product"].isna().sum())
    log.append(("Product names that could not be matched", unmatched))
    df = df.dropna(subset=["product"])

    as_text = df["units"].astype(str).str.contains(",")
    log.append(("Unit values converted from text to numbers", int(as_text.sum())))
    df["units"] = pd.to_numeric(df["units"].astype(str).str.replace(",", ""), errors="coerce")

    n = len(df)
    df = df[df["units"] > 0]
    log.append(("Dropped zero, negative or non-numeric units", n - len(df)))

    wide = df.pivot_table(index="product", columns="year", values="units", aggfunc="first")
    wide.columns = [f"units_{c}" for c in wide.columns]
    wide = wide.reindex(products["product"])

    wide["units_2023_source"] = "reported"
    carry = wide["units_2023"].isna()
    wide.loc[carry, "units_2023"] = wide.loc[carry, "units_2022"]
    wide.loc[carry, "units_2023_source"] = "carried forward"
    log.append(("2023 figures carried forward from 2022 (flagged)", int(carry.sum())))

    still_missing = wide[["units_2022", "units_2023"]].isna().any(axis=1)
    log.append(("Products still missing a figure", int(still_missing.sum())))

    out = wide.reset_index()
    out[["units_2022", "units_2023"]] = out[["units_2022", "units_2023"]].astype("Int64")
    log_df = pd.DataFrame(log, columns=["rule", "rows_affected"])
    return out, log_df


if __name__ == "__main__":
    products = pd.read_csv(ROOT / "data/raw/products.csv")
    raw = pd.read_csv(ROOT / "data/raw/raw_sales.csv", dtype={"units": str})
    clean_sales, log_df = clean(raw, products)
    (ROOT / "data/clean").mkdir(parents=True, exist_ok=True)
    clean_sales.to_csv(ROOT / "data/clean/clean_sales.csv", index=False)
    log_df.to_csv(ROOT / "data/clean/cleaning_log.csv", index=False)
    print(log_df.to_string(index=False))
