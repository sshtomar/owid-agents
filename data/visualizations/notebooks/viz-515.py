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
    mo.md("# Household Consumption as % of GDP — Methodology\n\nDocuments data pipeline for viz-515.")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NE-CON-PRVT-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    selected = {"Brazil", "India", "France", "Germany", "Japan", "China"}
    rows = [
        d for d in data
        if d["value"] is not None
        and d["countryName"] in selected
        and d["year"] >= 1990
    ]
    by_country = {}
    for r in rows:
        n = r["countryName"]
        if n not in by_country:
            by_country[n] = []
        by_country[n].append({"y": r["year"], "v": round(r["value"], 1)})
    for pts in by_country.values():
        pts.sort(key=lambda p: p["y"])
    for n, pts in by_country.items():
        first, last = pts[0], pts[-1]
        print(f"{n}: {first['v']}({first['y']}) → {last['v']}({last['y']}), change: {round(last['v']-first['v'],1)}")
    return by_country, rows, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — reveals diverging structural trajectories over 35 years
        - **Selection**: 6 major economies with contrasting consumption share dynamics
        - **Highlights**: China's exceptional collapse from ~50% to 34.6% (2010 trough) as
          investment-driven growth crowded out consumption; France is remarkably stable at ~54%;
          India also declined significantly; Japan trending slightly upward
        """
    )
    return


@app.cell
def _(json, by_country):
    chart_data = [{"n": n, "pts": pts} for n, pts in by_country.items()]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
