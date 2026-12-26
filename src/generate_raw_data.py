"""
Generate the raw, deliberately messy inputs for the emissions model.

Outputs (data/raw/):
  products.csv   one row per product: weight, price, fabric mix (clean reference table)
  raw_sales.csv  two years of unit sales with faults built in

Faults in raw_sales.csv: name case/spacing variants, units stored as text with
commas, one exact duplicate row, one negative value, and one product with no
2023 figure at all. Cleaning must deal with each of them.

Run:  python src/generate_raw_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

import assumptions as A

ROOT = Path(__file__).resolve().parents[1]


def build_products() -> pd.DataFrame:
    rows = []
    for rng_name, (w_scale, p_scale, items) in A.RANGES.items():
        for item in items:
            kg, price, mix = A.ITEMS[item]
            row = {
                "product": f"{rng_name} {item}",
                "range": rng_name,
                "item": item,
                "weight_kg": round(kg * w_scale, 3),
                "price_gbp": round(price * p_scale, 2),
            }
            for f in A.FIBRES:
                row[f"mix_{f}"] = mix.get(f, 0.0)
            rows.append(row)
    return pd.DataFrame(rows)


def build_true_sales(products: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    pop = products["item"].map(A.ITEM_POPULARITY) * products["range"].map(A.RANGE_POPULARITY)
    noise = rng.lognormal(0, 0.25, len(products))
    raw = (pop * noise).to_numpy()
    u2023 = raw / raw.sum() * A.TARGET_UNITS_2023
    u2022 = u2023 / A.GROWTH_2023 * rng.normal(1, 0.03, len(products))
    return pd.DataFrame({
        "product": products["product"],
        "units_2022": np.round(u2022).astype(int),
        "units_2023": np.round(u2023).astype(int),
    })


def make_messy(true_sales: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    long = true_sales.melt(id_vars="product", var_name="year", value_name="units")
    long["year"] = long["year"].str[-4:].astype(int)
    long = long.sort_values(["year", "product"]).reset_index(drop=True)

    def variant(name: str) -> str:
        r = rng.random()
        if r < 0.10:
            return name.upper()
        if r < 0.20:
            return f" {name} "
        if r < 0.28:
            return name.lower().replace("  ", " ")
        return name

    long["product_name"] = long["product"].map(variant)
    long["units"] = long["units"].astype(object)

    # units stored as text with thousands separators
    text = rng.random(len(long)) < 0.30
    long.loc[text, "units"] = long.loc[text, "units"].map(lambda v: f"{int(v):,}")

    # one product has no 2023 figure at all
    gap_product = long.loc[long["year"] == 2023, "product"].iloc[3]
    long = long[~((long["product"] == gap_product) & (long["year"] == 2023))]

    # one negative value (a bad entry) and one exact duplicate row
    neg_idx = long.index[long["year"] == 2022][5]
    long.loc[neg_idx, "units"] = -abs(int(str(long.loc[neg_idx, "units"]).replace(",", "")))
    dup = long.sample(1, random_state=int(rng.integers(1e6)))
    long = pd.concat([long, dup]).sample(frac=1, random_state=3).reset_index(drop=True)

    return long[["product_name", "year", "units"]], gap_product, neg_idx


def generate(seed: int = 42):
    rng = np.random.default_rng(seed)
    products = build_products()
    true_sales = build_true_sales(products, rng)
    raw_sales, gap_product, _ = make_messy(true_sales, rng)
    truth = {"sales": true_sales, "gap_product": gap_product}
    return products, raw_sales, truth


if __name__ == "__main__":
    products, raw_sales, truth = generate()
    (ROOT / "data/raw").mkdir(parents=True, exist_ok=True)
    products.to_csv(ROOT / "data/raw/products.csv", index=False)
    raw_sales.to_csv(ROOT / "data/raw/raw_sales.csv", index=False)
    print(f"{len(products)} products, {len(raw_sales)} raw sales rows written to data/raw/")
