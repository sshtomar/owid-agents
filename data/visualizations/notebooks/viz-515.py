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
        # Child Labour Rate — Top 25 Countries — Methodology

        Documents the data pipeline behind viz-515.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "sdg--8-7-1--SL_TLF_CHLDEC.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg = ["Africa", "Asia", "Europe", "OECD", "income", "Arab", "Caribbean",
           "Latin", "Sub-Saharan", "East Asia", "Middle East", "North America",
           "South Asia", "developing", "region", "island", "states", "World"]
    latest = {}
    for pt in data:
        n, y, v = pt["countryName"], pt["year"], pt["value"]
        if any(kw.lower() in n.lower() for kw in agg) or v is None:
            continue
        if n not in latest or y > latest[n][0]:
            latest[n] = (y, v)
    country_vals = sorted([(n, y, round(v, 1)) for n, (y, v) in latest.items()], key=lambda x: -x[2])
    print(f"Total countries: {len(country_vals)}")
    print("Top 10:", country_vals[:10])
    return agg, country_vals, latest


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — top 25 countries by child labour rate
        - **Country selection**: Top 25 by rate (SDG 8.7.1 — proportion of children 5-17
          engaged in economic activity and household chores)
        - **Color**: By rate level — darker red for highest rates
        - **Story**: Burundi (54%), Ethiopia (51%), Niger (45%) lead. Even outside sub-Saharan Africa,
          Honduras (34%) and Kyrgyzstan (23%) show high rates.
        - **Note**: Data years vary (2012-2023). Earlier data may undercount current situation.
        """
    )
    return


@app.cell
def _(json, country_vals):
    # Clean up long country names
    name_map = {
        "United Republic of Tanzania": "Tanzania",
        "Lao People's Democratic Republic": "Laos"
    }
    out = []
    for n, y, v in country_vals[:25]:
        display_n = name_map.get(n, n)
        out.append({"n": display_n, "v": v, "y": y})
    print(json.dumps(out, separators=(",", ":")))
    return (out,)


if __name__ == "__main__":
    app.run()
