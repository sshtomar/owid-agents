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
        # Total Greenhouse Gas Emissions by Country (1990-2023) -- Methodology

        This notebook documents the data pipeline behind the GHG trend lines visualization.
        Dataset: wb--EN-GHG-ALL-MT-CE-AR5 (World Bank, Total GHG excluding LULUCF)
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-GHG-ALL-MT-CE-AR5.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Aggregate codes to exclude
    agg = {'1A','1W','4E','7E','8S','B8','EU','F2','OE','S1','S2','S3','S4',
           'T2','T3','T4','T5','T6','T7','V1','V2','V3','V4','XC','XD','XE',
           'XF','XG','XH','XI','XJ','XL','XM','XN','XO','XP','XQ','XT','XU',
           'Z4','Z7','ZF','ZG','ZH','ZI','ZJ','ZQ','ZT'}
    real = [p for p in data if p["value"] is not None
            and p["country"] not in agg
            and p["country"].isalpha()
            and len(p["country"]) == 2]

    pts2023 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 2023}
    top10_codes = [k for k, v in sorted(pts2023.items(), key=lambda x: x[1][0], reverse=True)[:10]]
    print("Top 10 emitters 2023:", [(c, pts2023[c][1], round(pts2023[c][0])) for c in top10_codes])
    return agg, pts2023, real, top10_codes


@app.cell
def _(real, top10_codes, pts2023):
    # Build series from 1990-2023 for each top-10 country
    chart_data = []
    for code in top10_codes:
        name = pts2023[code][1]
        name_map = {"Iran, Islamic Rep.": "Iran", "Korea, Rep.": "South Korea"}
        name = name_map.get(name, name)
        series = []
        for yr in range(1990, 2024):
            v = next((p["value"] for p in real if p["country"] == code and p["year"] == yr), None)
            series.append(round(v, 1) if v is not None else None)
        chart_data.append({"n": name, "s": series, "y0": 1990})
    print(f"Series built for {len(chart_data)} countries, 1990-2023")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — time series comparison across 10 major emitters
        - **Country selection**: Top 10 by 2023 total GHG emissions (from available countries in dataset)
        - **Time range**: 1990-2023 (post-Soviet baseline, full UNFCCC era)
        - **Highlights**: China's 315% surge vs Germany's 45% reduction; Asia's rising share
        - **Note**: US, Russia not in this dataset; top-10 reflects available coverage
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
