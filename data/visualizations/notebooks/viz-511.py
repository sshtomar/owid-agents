import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import json
    from pathlib import Path
    return json, mo, Path


@app.cell
def _(mo):
    mo.md(
        """
        # Cervical Cancer Screening Coverage — Methodology

        Visualizes the global gap in cervical cancer screening access using
        WHO GHO indicator NCD_CXCA_SCREENED_WITHIN_TIMEPERIOD (2022).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NCD_CXCA_SCREENED_WITHIN_TIMEPERIOD.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Filter to 3-letter ISO codes, 2022, deduplicate
    seen = set()
    unique = {}
    for p in data:
        if p["value"] is not None and len(p["country"]) == 3 and p["year"] == 2022:
            if p["country"] not in seen:
                seen.add(p["country"])
                unique[p["country"]] = p["value"]
    vals = sorted(unique.values())
    print(f"Countries: {len(unique)}")
    print(f"Value range: {min(vals):.0f}% – {max(vals):.0f}%")
    return seen, unique, vals


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — single-year cross-country comparison
        - **Country selection**: 39 countries sampled from bottom, middle, and top of the distribution
        - **Color**: Diverging warm/cool ramp from red (< 5%) to green (≥ 75%)
        - **Highlights**: Egypt, India, Pakistan screen < 2%; Sweden, Germany, Colombia > 89%
        """
    )
    return


@app.cell
def _(json, unique):
    names = {
        "BEN": "Benin", "MRT": "Mauritania", "EGY": "Egypt", "IND": "India",
        "PAK": "Pakistan", "SDN": "Sudan", "TLS": "Timor-Leste", "MDG": "Madagascar",
        "MMR": "Myanmar", "NER": "Niger", "ETH": "Ethiopia", "BGD": "Bangladesh",
        "IDN": "Indonesia", "MOZ": "Mozambique", "NGA": "Nigeria", "VNM": "Vietnam",
        "UGA": "Uganda", "GHA": "Ghana", "UKR": "Ukraine", "BRA": "Brazil",
        "ZAF": "South Africa", "CHN": "China", "ROU": "Romania", "THA": "Thailand",
        "FIN": "Finland", "MEX": "Mexico", "GBR": "UK", "FRA": "France",
        "TUR": "Turkey", "PRT": "Portugal", "ESP": "Spain", "NOR": "Norway",
        "ITA": "Italy", "CZE": "Czechia", "POL": "Poland", "HUN": "Hungary",
        "COL": "Colombia", "DEU": "Germany", "SWE": "Sweden"
    }
    chart_data = sorted(
        [{"n": names[k], "v": unique[k]} for k in names if k in unique],
        key=lambda x: x["v"]
    )
    print(json.dumps(chart_data, separators=(",", ":")))
    return chart_data, names


if __name__ == "__main__":
    app.run()
