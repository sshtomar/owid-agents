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
        # Energy Import Dependency: 1990 vs 2022 -- Methodology

        Dataset: wb--EG-IMP-CONS-ZS (World Bank, Net energy imports as % of energy use)
        Negative values = net energy exporter.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-IMP-CONS-ZS.json"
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

    pts1990 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 1990}
    pts2022 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 2022}
    pts2021 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 2021}
    print(f"1990 countries: {len(pts1990)}, 2022 countries: {len(pts2022)}")
    return agg, pts1990, pts2021, pts2022, real


@app.cell
def _(pts1990, pts2021, pts2022):
    name_map = {
        "Iran, Islamic Rep.": "Iran",
        "Korea, Rep.": "South Korea",
        "Egypt, Arab Rep.": "Egypt",
        "Hong Kong SAR, China": "Hong Kong",
    }
    picks = ['IL','JP','KR','BE','IE','DE','IT','GR','FR','AT','FI','IN','BR','EG','EE','KZ','CA','CO','IR','BH']
    chart_data = []
    for code in picks:
        yr_b = pts2022.get(code) or pts2021.get(code)
        yr_a = pts1990.get(code)
        if yr_a and yr_b:
            name = name_map.get(yr_a[1], yr_a[1])
            chart_data.append({"n": name, "a": round(yr_a[0], 1), "b": round(yr_b[0], 1)})
    print(f"Chart entries: {len(chart_data)}")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — before/after comparison at two time points
        - **Country selection**: 20 countries representing energy importers, exporters, and notable transitions
        - **Time range**: 1990 vs 2022 (three decades of energy policy change)
        - **Highlights**: Israel's switch (99%->26%, Mediterranean gas); Germany's rising dependency
          (48%->72%); Brazil crossing into net exporter territory (-7%); Iran's reduced export
          capacity under sanctions (-170%->-29%)
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
