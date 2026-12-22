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
        # Maternity Cash Benefit Coverage — Methodology

        Documents the data pipeline behind viz-514.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "sdg--1-3-1--SI_COV_MATNL.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg = ["Africa", "Asia", "Europe", "OECD", "income", "Arab", "Caribbean",
           "Latin", "Sub-Saharan", "East Asia", "Middle East", "North America",
           "South Asia", "developing", "region", "island", "states", "World",
           "Central America", "Guadeloupe", "Martinique"]
    latest = {}
    for pt in data:
        n, y, v = pt["countryName"], pt["year"], pt["value"]
        if any(kw.lower() in n.lower() for kw in agg) or v is None:
            continue
        if n not in latest or y > latest[n][0]:
            latest[n] = (y, v)
    country_vals = sorted([(n, y, round(v, 1)) for n, (y, v) in latest.items()], key=lambda x: x[2])
    print(f"Countries: {len(country_vals)}")
    return agg, country_vals, latest


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — compare coverage across 27 countries from low to high
        - **Country selection**: Spans the full spectrum from 0% (Somalia) to 100% (France, Norway, Denmark)
          Includes major economies (India, China, Brazil, Japan) showing surprising mid-range values
        - **Color**: By value band — red for <10%, amber for 10-50%, green for >50%
        - **Story**: Many high-income countries provide near-universal coverage.
          Sub-Saharan Africa barely reaches 1-2%. Japan (41.8%) and China (24.2%) are surprisingly low.
        """
    )
    return


@app.cell
def _(json, country_vals):
    selected_countries = [
        "Somalia", "South Sudan", "Angola", "Mozambique",
        "Guinea", "Rwanda", "Chad", "Nepal", "Nigeria",
        "Morocco", "Kenya", "Uganda", "Mexico", "China",
        "Argentina", "Bangladesh", "Chile", "Japan", "Brazil",
        "Malaysia", "India", "Germany", "Australia", "Canada",
        "France", "Norway", "Denmark"
    ]
    out = []
    for c in selected_countries:
        for n, y, v in country_vals:
            if n == c:
                out.append({"n": n, "v": v, "y": y})
                break
    out.sort(key=lambda x: x["v"])
    print(json.dumps(out, separators=(",", ":")))
    return (out,)


if __name__ == "__main__":
    app.run()
