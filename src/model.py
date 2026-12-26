"""
Stage-by-stage emissions model, scenarios, uncertainty and cost per tonne.

Boundary: cradle to gate (fibre to finished garment arriving in the UK).
Everything is driven by the invented factors in assumptions.py.

Public functions
  load_inputs()          products + clean sales merged into one table
  scenario_mix(...)      fabric-mix matrix after a material switch
  point_estimate(...)    emissions by stage for one scenario, central factors
  monte_carlo(...)       paired uncertainty draws for every scenario
  summarise(...)         median and 90% interval for each scenario
"""

from pathlib import Path

import numpy as np
import pandas as pd

import assumptions as A

ROOT = Path(__file__).resolve().parents[1]
MIX_COLS = [f"mix_{f}" for f in A.FIBRES]
IDX = {f: i for i, f in enumerate(A.FIBRES)}

SCENARIOS = {
    "Baseline": {},
    "Recycled cotton": {"swap": "recycled_cotton"},
    "Organic cotton": {"swap": "organic_cotton"},
    "Cleaner processing": {"processing_cut": A.PROCESSING_PROGRAMME_CUT},
}


def load_inputs(year: int = 2023) -> pd.DataFrame:
    products = pd.read_csv(ROOT / "data/raw/products.csv")
    sales = pd.read_csv(ROOT / "data/clean/clean_sales.csv")
    df = products.merge(sales, on="product", how="left", validate="one_to_one")
    df["units"] = df[f"units_{year}"].astype(float)
    return df


def scenario_mix(df: pd.DataFrame, swap: str | None = None) -> np.ndarray:
    """Fabric-mix matrix (products x fibres). A swap moves all conventional cotton to another fibre."""
    m = df[MIX_COLS].to_numpy(dtype=float).copy()
    if swap:
        m[:, IDX[swap]] += m[:, IDX["cotton"]]
        m[:, IDX["cotton"]] = 0.0
    return m


def point_estimate(df: pd.DataFrame, scenario: str = "Baseline") -> pd.DataFrame:
    """Emissions per product by stage (kgCO2e per item and tonnes for the year), central factors."""
    cfg = SCENARIOS[scenario]
    mix = scenario_mix(df, cfg.get("swap"))
    w = df["weight_kg"].to_numpy()
    acq_f = np.array([A.ACQUISITION[f] for f in A.FIBRES])
    proc = A.PROCESSING * (1 - cfg.get("processing_cut", 0.0))
    per_item = pd.DataFrame({
        "Material acquisition": (mix * acq_f).sum(axis=1) * w,
        "Material processing": proc * w,
        "Assembly": A.ASSEMBLY * w,
        "Packaging": A.PACKAGING_PER_ITEM,
        "Distribution": A.DISTRIBUTION * w,
    })
    per_item.insert(0, "product", df["product"].values)
    per_item["kg_per_item"] = per_item[A.STAGES].sum(axis=1)
    per_item["units"] = df["units"].values
    per_item["tonnes"] = per_item["kg_per_item"] * per_item["units"] / 1000
    return per_item


def _draws(n: int, rng: np.random.Generator):
    """One shared set of factor multipliers per draw, so scenarios are compared like for like."""
    def lognorm(sd, size):
        s = np.sqrt(np.log(1 + sd**2))
        return rng.lognormal(-0.5 * s**2, s, size)

    acq = np.column_stack([lognorm(A.UNCERTAINTY["acquisition"][f], n) for f in A.FIBRES])
    return {
        "acq": acq,
        "proc": lognorm(A.UNCERTAINTY["processing"], n),
        "asm": lognorm(A.UNCERTAINTY["assembly"], n),
        "pack": lognorm(A.UNCERTAINTY["packaging"], n),
        "dist": lognorm(A.UNCERTAINTY["distribution"], n),
    }


def _total_tonnes(df, cfg, d):
    units = df["units"].to_numpy()
    w = df["weight_kg"].to_numpy()
    mix = scenario_mix(df, cfg.get("swap"))
    fibre_kg = (mix * (units * w)[:, None]).sum(axis=0)           # kg of each fibre sold
    total_kg = (units * w).sum()
    acq_f = np.array([A.ACQUISITION[f] for f in A.FIBRES])
    acq = (fibre_kg * acq_f * d["acq"]).sum(axis=1)
    proc = total_kg * A.PROCESSING * (1 - cfg.get("processing_cut", 0.0)) * d["proc"]
    asm = total_kg * A.ASSEMBLY * d["asm"]
    pack = units.sum() * A.PACKAGING_PER_ITEM * d["pack"]
    dist = total_kg * A.DISTRIBUTION * d["dist"]
    return (acq + proc + asm + pack + dist) / 1000


def _extra_cost(df, scenario, n, rng):
    """Extra annual cost in GBP for a scenario, one triangular draw per simulation."""
    cfg = SCENARIOS[scenario]
    units, w = df["units"].to_numpy(), df["weight_kg"].to_numpy()
    if "swap" in cfg:
        cotton_kg = (df["mix_cotton"].to_numpy() * units * w).sum()
        lo, mode, hi = A.COST_PREMIUM[cfg["swap"]]
        return cotton_kg * rng.triangular(lo, mode, hi, n)
    if "processing_cut" in cfg:
        lo, mode, hi = A.PROCESSING_PROGRAMME_COST
        return (units * w).sum() * rng.triangular(lo, mode, hi, n)
    return np.zeros(n)


def monte_carlo(df: pd.DataFrame, n: int = 10_000, seed: int = 7) -> pd.DataFrame:
    """Paired draws: each row is one simulation, every scenario uses the same factor multipliers."""
    rng = np.random.default_rng(seed)
    d = _draws(n, rng)
    out = {}
    for name, cfg in SCENARIOS.items():
        out[f"{name}|tonnes"] = _total_tonnes(df, cfg, d)
    base = out["Baseline|tonnes"]
    for name in SCENARIOS:
        if name == "Baseline":
            continue
        saved = base - out[f"{name}|tonnes"]
        cost = _extra_cost(df, name, n, rng)
        out[f"{name}|saved_t"] = saved
        out[f"{name}|pct_change"] = -saved / base * 100
        out[f"{name}|extra_cost"] = cost
        out[f"{name}|cost_per_t"] = cost / saved
    return pd.DataFrame(out)


def summarise(draws: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name in SCENARIOS:
        r = {"scenario": name,
             "tonnes_p50": draws[f"{name}|tonnes"].median(),
             "tonnes_p5": draws[f"{name}|tonnes"].quantile(0.05),
             "tonnes_p95": draws[f"{name}|tonnes"].quantile(0.95)}
        if name != "Baseline":
            pc = draws[f"{name}|pct_change"]
            # cost per tonne only means something where the draw actually saves carbon
            cp = draws.loc[draws[f"{name}|saved_t"] > 0, f"{name}|cost_per_t"]
            r.update({
                "pct_change_p50": pc.median(), "pct_change_p5": pc.quantile(0.05),
                "pct_change_p95": pc.quantile(0.95),
                "prob_reduction": float((draws[f"{name}|saved_t"] > 0).mean()),
                "extra_cost_p50": draws[f"{name}|extra_cost"].median(),
                "cost_per_t_p50": cp.median(), "cost_per_t_p5": cp.quantile(0.05),
                "cost_per_t_p95": cp.quantile(0.95),
            })
        rows.append(r)
    return pd.DataFrame(rows)


def break_even_premium(df: pd.DataFrame, swap: str) -> float:
    """Extra GBP per kg of cotton at which the switch costs exactly the benchmark carbon price per tonne."""
    saving_per_kg = A.ACQUISITION["cotton"] - A.ACQUISITION[swap]      # kgCO2e per kg swapped
    return saving_per_kg / 1000 * A.CARBON_PRICE


def pass_through_by_range(df: pd.DataFrame, swap: str = "organic_cotton") -> pd.DataFrame:
    """Median extra cost per garment if a material switch were passed on in full, as % of price."""
    lo, mode, hi = A.COST_PREMIUM[swap]
    mean_premium = (lo + mode + hi) / 3
    d = df.copy()
    d["extra_gbp"] = d["mix_cotton"] * d["weight_kg"] * mean_premium
    d["extra_pct"] = d["extra_gbp"] / d["price_gbp"] * 100
    g = d.groupby("range").apply(lambda x: pd.Series({
        "units": x["units"].sum(),
        "avg_extra_gbp": np.average(x["extra_gbp"], weights=x["units"]),
        "avg_extra_pct": np.average(x["extra_pct"], weights=x["units"]),
    }), include_groups=False)
    return g.reindex(list(A.RANGES))
