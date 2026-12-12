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
        # Logistics Performance Index (2007–2022) -- Methodology

        Dataset: wb--LP-LPI-OVRL-XQ (World Bank, Logistics Performance Index: Overall 1-5)
        Scores reflect quality of trade-related infrastructure, efficiency, and customs procedures.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--LP-LPI-OVRL-XQ.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg = {'1A','1W','4E','7E','8S','B8','EU','F2','OE','S1','S2','S3','S4',
           'T2','T3','T4','T5','T6','T7','V1','V2','V3','V4','XC','XD','XE',
           'XF','XG','XH','XI','XJ','XL','XM','XN','XO','XP','XQ','XT','XU',
           'Z4','Z7','ZF','ZG','ZH','ZI','ZJ','ZQ','ZT'}
    real = [p for p in data if p["value"] is not None
            and p["country"] not in agg
            and p["country"].isalpha()
            and len(p["country"]) == 2]

    years = [2007, 2010, 2012, 2014, 2016, 2018, 2022]
    pts2022 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 2022}
    top24_codes = [k for k, v in sorted(pts2022.items(), key=lambda x: x[1][0], reverse=True)[:24]]
    print("Top 24 by 2022:", [(c, round(pts2022[c][0], 2)) for c in top24_codes])
    return agg, pts2022, real, top24_codes, years


@app.cell
def _(real, top24_codes, pts2022, years):
    name_map = {
        "Hong Kong SAR, China": "Hong Kong",
        "Korea, Rep.": "South Korea",
    }
    chart_data = []
    for code in top24_codes:
        name = pts2022[code][1]
        name = name_map.get(name, name)
        series = []
        for yr in years:
            v = next((p["value"] for p in real if p["country"] == code and p["year"] == yr), None)
            series.append(round(v, 2) if v is not None else None)
        e = series[0] if series[0] is not None else next((v for v in series if v is not None), None)
        l = series[-1] if series[-1] is not None else next((v for v in reversed(series) if v is not None), None)
        chart_data.append({"n": name, "s": series, "e": e, "l": l, "y0": 2007})
    print(f"Chart entries: {len(chart_data)}")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Sparkline grid — 24 countries, 7 measurement years 2007-2022
        - **Country selection**: Top 24 by 2022 LPI score
        - **Highlights**: Greece dramatically recovered after 2012 crisis (2.83->3.7);
          China steady rise (3.32->3.7); South Korea closed gap with top performers
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
