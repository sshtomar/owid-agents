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
        # Drowning Death Rates — Methodology

        Visualizes age-standardized drowning mortality rates using
        WHO GHO indicator SA_0000001441 (2002–2004).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--SA_0000001441.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Deduplicate: one value per country, prefer 2004 over 2002
    by_country = {}
    for p in data:
        if p["value"] is not None and len(p["country"]) == 3:
            code = p["country"]
            if code not in by_country or p["year"] > by_country[code]["year"]:
                by_country[code] = p
    vals = sorted(by_country.values(), key=lambda x: x["value"], reverse=True)
    print(f"Countries: {len(by_country)}")
    print(f"Top 3: {[(p['country'], p['value']) for p in vals[:3]]}")
    print(f"Value range: {min(p['value'] for p in vals):.2f} – {max(p['value'] for p in vals):.2f}")
    return by_country, vals


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — cross-country comparison at a point in time
        - **Country selection**: Top 20 highest-rate + 8 lowest-rate countries
        - **Color**: Sequential warm ramp — dark red (≥ 20) to light green (< 1)
        - **Highlights**: Rwanda (36.6), Burundi (34.3) vs Germany (0.2), UK (0.1)
        - **Story**: Central/East Africa and Caribbean small island states have rates 100-300× higher than Western Europe
        """
    )
    return


@app.cell
def _(json, by_country):
    names = {
        "RWA": "Rwanda", "BDI": "Burundi", "SYC": "Seychelles", "COD": "DR Congo",
        "VCT": "St Vincent", "GRD": "Grenada", "TZA": "Tanzania", "BLR": "Belarus",
        "KNA": "St Kitts", "BLZ": "Belize", "SLE": "Sierra Leone", "AGO": "Angola",
        "UGA": "Uganda", "ATG": "Antigua", "CHN": "China", "MLI": "Mali",
        "IRQ": "Iraq", "TKM": "Turkmenistan", "RUS": "Russia", "EST": "Estonia",
        "AUS": "Australia", "ISR": "Israel", "USA": "USA",
        "BEL": "Belgium", "ARM": "Armenia", "DEU": "Germany", "GBR": "UK", "ISL": "Iceland"
    }
    chart_data = sorted(
        [{"n": names[k], "v": round(by_country[k]["value"], 2)}
         for k in names if k in by_country],
        key=lambda x: x["v"], reverse=True
    )
    print(json.dumps(chart_data, separators=(",", ":")))
    return chart_data, names


if __name__ == "__main__":
    app.run()
