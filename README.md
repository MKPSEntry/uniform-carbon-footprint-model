# Mapping the Carbon Footprint of a Uniform Range

A stage-by-stage emissions model for a fictional uniform range, with sales-weighted scenarios, an uncertainty range and a cost-per-tonne view. It is a rebuild, in Python, of an analysis I completed on real data. **All inputs here are invented**, so the findings describe this fictional range only.

## The question
Where do the emissions in a uniform supply chain come from, which changes would cut them most, and what does each tonne saved cost?

## What is in the project
| Step | File | What it does |
|---|---|---|
| Assumptions | `src/assumptions.py` | Every invented factor, price and uncertainty in one place |
| Raw data | `src/generate_raw_data.py` | Product table plus a deliberately messy sales table |
| Cleaning | `src/clean_data.py` | Logged rules; flags (not hides) a missing year |
| Model | `src/model.py` | Stage model, scenarios, Monte Carlo, cost per tonne |
| Tests | `tests/test_pipeline.py` | 9 checks, including cleaned data against known truth |
| Analysis | `notebooks/emissions_model.ipynb` | The story, with five charts |
| Summary | `docs/portfolio_summary.md` | One-page write-up |

## How to run
1. `pip install -r requirements.txt`
2. `python src/generate_raw_data.py`
3. `python src/clean_data.py`
4. `python -m pytest`
5. Open `notebooks/emissions_model.ipynb`

## Method in brief
- Approach follows ISO 14040 (life cycle assessment) and ISO 14067 (carbon footprint of products), cradle to gate.
- Five stages: material acquisition, processing, assembly, packaging, distribution.
- Uncertainty: 10,000 simulations with log-normal multipliers on every factor. All scenarios share the same draws as the baseline, so comparisons are like for like.
- Cost per tonne: extra cost (triangular range) divided by tonnes saved in the same simulation.

## Headline results (invented data)
- About 489 tCO2e a year for around 240,000 items; processing is 50% of it.
- Ten of 25 products produce 72% of the footprint (hoodies lead).
- Recycled cotton, organic cotton and cleaner processing each cut about 7%, but only cleaner processing is certain to cut anything.
- Cleaner processing costs about £226 per tonne against £558 (recycled) and £1,012 (organic) for the cotton swaps; the benchmark is £80.

## Limitations
- Invented inputs, average factors, cradle to gate only, uniform processing per kilogram of fabric.
- The cost ranking depends on assumed premiums, so the break-even premium is the safer takeaway.
- No licensed database values (such as ecoinvent) are used or published.

## Questions I would want challenged
- Do garment weights and size assumptions reflect what women and girls actually buy and wear?
- If a material switch raised prices, who would pay, and is that a fair place for the cost to land?
