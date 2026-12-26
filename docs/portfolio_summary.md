# Portfolio Summary: Mapping the Carbon Footprint of a Uniform Range

*Draft in my own voice. Please review before publishing.*

## Overview
- Rebuilt in Python from an analysis I completed on real data, using an invented uniform range so nothing confidential is shown.
- Estimates cradle-to-gate emissions stage by stage, tests three reduction levers, and adds an uncertainty range and a cost-per-tonne view that the original did not have.
- Skills shown: Python (pandas, NumPy, matplotlib), Monte Carlo simulation, data cleaning with logged rules, automated tests, and clear communication of uncertainty.

## What I found (invented data)
- Total of about 489 tonnes CO2e for roughly 240,000 items, of which processing is 50%, assembly 24%, acquisition 24%, and packaging and distribution together around 2%.
- Four hoodie lines make up 44% of the footprint, and ten of 25 products make up 72%, so effort is best focused on a short list.
- Recycled cotton (-7.6%), organic cotton (-6.8%) and cleaner processing (-7.4%) look similar on a central estimate. However, the cotton swaps have a 91 to 94% chance of cutting emissions at all, whilst cleaner processing is certain to, because processing is the largest and best-understood stage.
- On the assumed premiums, the cotton swaps cost around £558 to £1,012 per tonne, against about £226 for cleaner processing and an illustrative benchmark of £80.

## How I built it
- Generated raw data with faults built in (name variants, numbers as text, a duplicate, a negative value and a missing year), then cleaned it with a logged script.
- Flagged the missing figure as carried forward rather than hiding it.
- Tested that cleaning recovers the known true values, that stages add to the total, and that every scenario uses paired simulation draws.

## Results and Reflections
- **What worked.** Sharing simulation draws across scenarios made the comparison fair, and reporting the chance of a cut is more honest than one percentage.
- **What I was pleased with.** The same pattern of messy data, logged cleaning and tests now runs across all three projects.
- **What I would do differently.** On reflection, I would add the washing and use phase, which can outweigh the stages shown, and ask suppliers for processing data first.
- **A question I would ask others.** Weights, sizes and prices drive the results, so it is worth checking they reflect what women and girls actually buy, and who would bear the cost of a price rise.
