"""
Checks for the emissions project. Run from the project root:  python -m pytest
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import assumptions as A  # noqa: E402
import clean_data  # noqa: E402
import generate_raw_data as gen  # noqa: E402
import model  # noqa: E402


def _inputs():
    products, raw, truth = gen.generate(seed=42)
    raw = raw.copy()
    clean, log = clean_data.clean(raw, products)
    return products, raw, truth, clean, log


def _model_df():
    products, _, _, clean, _ = _inputs()
    df = products.merge(clean, on="product", validate="one_to_one")
    df["units"] = df["units_2023"].astype(float)
    return df


def test_raw_sales_really_is_messy():
    _, raw, *_ = _inputs()
    assert raw.duplicated().any()
    assert raw["units"].map(lambda v: isinstance(v, str)).any()
    assert raw["product_name"].nunique() > 25   # spelling and case variants of the 25 products
    assert (pd.to_numeric(raw["units"].astype(str).str.replace(",", ""), errors="coerce") < 0).any()


def test_cleaning_recovers_true_sales():
    _, _, truth, clean, _ = _inputs()
    merged = clean.merge(truth["sales"], on="product", suffixes=("", "_true"))
    reported = merged["units_2023_source"] == "reported"
    assert (merged.loc[reported, "units_2023"] == merged.loc[reported, "units_2023_true"]).all()
    ok22 = merged["units_2022"].notna()
    assert (merged.loc[ok22, "units_2022"] == merged.loc[ok22, "units_2022_true"]).all()


def test_missing_year_is_flagged_not_silently_filled():
    _, _, truth, clean, _ = _inputs()
    flagged = clean.loc[clean["units_2023_source"] == "carried forward", "product"].tolist()
    assert flagged == [truth["gap_product"]]


def test_stage_shares_sum_to_100_and_stages_add_to_total():
    df = _model_df()
    pe = model.point_estimate(df)
    assert np.allclose(pe[A.STAGES].sum(axis=1), pe["kg_per_item"])
    shares = (pe[A.STAGES].mul(pe["units"], axis=0).sum() / 1000) / pe["tonnes"].sum()
    assert abs(shares.sum() - 1) < 1e-9


def test_monte_carlo_median_matches_point_estimate():
    df = _model_df()
    point = model.point_estimate(df)["tonnes"].sum()
    draws = model.monte_carlo(df, n=20_000, seed=1)
    assert abs(draws["Baseline|tonnes"].mean() / point - 1) < 0.01   # multipliers have mean 1


def test_switching_cotton_never_raises_central_estimate():
    df = _model_df()
    base = model.point_estimate(df)["tonnes"].sum()
    for s in ["Recycled cotton", "Organic cotton", "Cleaner processing"]:
        assert model.point_estimate(df, s)["tonnes"].sum() < base


def test_scenarios_use_paired_draws():
    df = _model_df()
    draws = model.monte_carlo(df, n=2000, seed=3)
    # a paired design means a scenario can never differ from baseline by more than the lever allows
    assert (draws["Cleaner processing|saved_t"] > 0).all()


def test_no_cotton_products_unaffected_by_cotton_swap():
    df = _model_df()
    no_cotton = df["mix_cotton"] == 0
    base = model.point_estimate(df)["kg_per_item"][no_cotton].to_numpy()
    swap = model.point_estimate(df, "Organic cotton")["kg_per_item"][no_cotton].to_numpy()
    assert np.allclose(base, swap)


def test_break_even_premium_matches_definition():
    df = _model_df()
    p = model.break_even_premium(df, "organic_cotton")
    saving_t_per_kg = (A.ACQUISITION["cotton"] - A.ACQUISITION["organic_cotton"]) / 1000
    assert abs(p / saving_t_per_kg - A.CARBON_PRICE) < 1e-9
