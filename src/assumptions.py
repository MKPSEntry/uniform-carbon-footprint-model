"""
All invented inputs for the emissions model in one place.

Every number here is a made-up, illustrative assumption. None comes from a
licensed database, supplier or real organisation. In a real project each would
be replaced with a sourced factor and given a documented uncertainty.
"""

FIBRES = ["cotton", "organic_cotton", "recycled_cotton", "viscose", "polyester", "elastane"]

# kgCO2e per kg of fibre, material acquisition stage (the stage that differs by fibre)
ACQUISITION = {
    "cotton": 1.90,
    "organic_cotton": 1.10,
    "recycled_cotton": 1.00,
    "viscose": 2.30,
    "polyester": 2.60,
    "elastane": 5.00,
}

# kgCO2e per kg of fabric, same for every fibre (a simplifying assumption)
PROCESSING = 4.50   # spinning, knitting, dyeing, finishing
ASSEMBLY = 2.20     # cut and sew
DISTRIBUTION = 0.12  # port to port plus road
PACKAGING_PER_ITEM = 0.02  # kgCO2e per garment

STAGES = ["Material acquisition", "Material processing", "Assembly", "Packaging", "Distribution"]

# Relative uncertainty (one standard deviation of a log-normal multiplier).
# Organic and recycled acquisition factors are less well established, so wider.
UNCERTAINTY = {
    "acquisition": {
        "cotton": 0.25, "organic_cotton": 0.35, "recycled_cotton": 0.35,
        "viscose": 0.25, "polyester": 0.25, "elastane": 0.30,
    },
    "processing": 0.20,
    "assembly": 0.15,
    "packaging": 0.20,
    "distribution": 0.30,
}

# Extra cost per kg of cotton swapped, in GBP: (low, most likely, high) for a triangular draw
COST_PREMIUM = {
    "organic_cotton": (0.40, 0.80, 1.40),
    "recycled_cotton": (0.20, 0.45, 0.90),
}
# Supplier energy programme: cost per kg of all fabric, and the cut it gives to processing emissions
PROCESSING_PROGRAMME_COST = (0.05, 0.12, 0.30)
PROCESSING_PROGRAMME_CUT = 0.15

# Illustrative carbon price used as a benchmark, GBP per tonne CO2e
CARBON_PRICE = 80.0

# Fictional uniform range. Garment weight (kg) and fabric mix for the "base" size.
ITEMS = {
    #  item           kg    price  mix
    "Polo":        (0.20, 14.0, {"cotton": 0.60, "polyester": 0.35, "elastane": 0.05}),
    "T-shirt":     (0.17, 10.0, {"cotton": 0.95, "elastane": 0.05}),
    "Hoodie":      (0.50, 28.0, {"cotton": 0.80, "polyester": 0.20}),
    "Leggings":    (0.22, 16.0, {"cotton": 0.85, "elastane": 0.15}),
    "Joggers":     (0.35, 20.0, {"cotton": 0.85, "polyester": 0.15}),
    "Fleece":      (0.45, 30.0, {"polyester": 1.00}),
    "Neckerchief": (0.05, 6.0,  {"viscose": 1.00}),
    "Cap":         (0.08, 8.0,  {"cotton": 0.50, "polyester": 0.50}),
}

# Age ranges: weight scale, price scale, and which items they stock
RANGES = {
    "Little (4-7)":   (0.60, 0.80, ["Polo", "T-shirt", "Hoodie", "Leggings", "Neckerchief"]),
    "Junior (7-10)":  (0.75, 0.90, ["Polo", "T-shirt", "Hoodie", "Leggings", "Neckerchief"]),
    "Youth (10-14)":  (0.90, 1.00, ["Polo", "T-shirt", "Hoodie", "Leggings", "Joggers"]),
    "Senior (14-18)": (1.00, 1.05, ["Polo", "T-shirt", "Hoodie", "Leggings", "Fleece"]),
    "Adult leader":   (1.15, 1.10, ["Polo", "T-shirt", "Hoodie", "Fleece", "Cap"]),
}

# Relative popularity of each item and range (drives invented sales volumes)
ITEM_POPULARITY = {"Polo": 1.0, "T-shirt": 1.1, "Hoodie": 1.3, "Leggings": 0.9, "Joggers": 0.5,
                   "Fleece": 0.35, "Neckerchief": 0.6, "Cap": 0.12}
RANGE_POPULARITY = {"Little (4-7)": 1.0, "Junior (7-10)": 1.3, "Youth (10-14)": 0.9,
                    "Senior (14-18)": 0.35, "Adult leader": 0.3}

TARGET_UNITS_2023 = 240_000
GROWTH_2023 = 1.03
