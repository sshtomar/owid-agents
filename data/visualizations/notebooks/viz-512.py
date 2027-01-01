import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import json
    import statistics
    import re
    from pathlib import Path
    return json, mo, re, statistics, Path


@app.cell
def _(mo):
    mo.md(
        """
        # Child Mortality Ages 5-9 — Methodology

        Documents the data pipeline for viz-512: horizontal bar chart of
        child mortality rates (ages 5-9) across 36 countries in 2024.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--WHOSIS_000016.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, re, statistics):
    iso_names = {
        "NER": "Niger", "SOM": "Somalia", "SLE": "Sierra Leone", "SSD": "South Sudan",
        "NGA": "Nigeria", "MDG": "Madagascar", "CMR": "Cameroon", "COD": "DR Congo",
        "TCD": "Chad", "MLI": "Mali", "BFA": "Burkina Faso", "GIN": "Guinea",
        "MOZ": "Mozambique", "AGO": "Angola", "ETH": "Ethiopia", "UGA": "Uganda",
        "TZA": "Tanzania", "KEN": "Kenya", "GHA": "Ghana", "ZMB": "Zambia",
        "BGD": "Bangladesh", "PAK": "Pakistan", "IND": "India", "NPL": "Nepal",
        "HTI": "Haiti", "EGY": "Egypt", "IDN": "Indonesia", "PHL": "Philippines",
        "BRA": "Brazil", "CHN": "China", "ZAF": "South Africa", "MYS": "Malaysia",
        "ARG": "Argentina", "MEX": "Mexico", "KOR": "South Korea",
        "JPN": "Japan", "DEU": "Germany", "FRA": "France", "GBR": "UK",
        "AUS": "Australia", "USA": "United States", "SWE": "Sweden",
        "NOR": "Norway", "FIN": "Finland", "ISL": "Iceland",
        "MWI": "Malawi",
    }

    by_country = {}
    for d in data:
        if d["year"] == 2024 and d["value"] is not None and d["country"] in iso_names:
            c = d["country"]
            if c not in by_country:
                by_country[c] = []
            by_country[c].append(d["value"])

    # Take median of multiple values per country (sex-disaggregated data)
    named = {iso_names[c]: round(statistics.median(v), 2) for c, v in by_country.items()}
    sorted_vals = sorted(named.items(), key=lambda x: -x[1])
    print(f"Countries with 2024 data: {len(sorted_vals)}")
    for n, v in sorted_vals[:10]:
        print(f"  {n}: {v:.2f}")
    return by_country, iso_names, named, sorted_vals


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — clear ranking comparison across many entities
        - **Year**: 2024 (most recent, widest coverage)
        - **Sex**: Median of available sex-disaggregated values per country
        - **Color**: Warm ramp from high (>10 deaths) to low (<1)
        - **Highlight**: Niger (17.8) vs Iceland (0.17) — a 105-fold gap
        """
    )
    return


@app.cell
def _(json, sorted_vals):
    chart_data = [{"n": n, "v": v} for n, v in sorted_vals]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
