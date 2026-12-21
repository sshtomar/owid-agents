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
    mo.md("# Coal Rents as Share of GDP — Methodology\n\nDocuments data pipeline for viz-513.")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NY-GDP-COAL-RT-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    selected = {"Australia", "China", "India", "Indonesia", "Colombia", "Kazakhstan"}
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
        by_country[n].append({"y": r["year"], "v": round(r["value"], 2)})
    for pts in by_country.values():
        pts.sort(key=lambda p: p["y"])
    for n, pts in by_country.items():
        mx = max(p["v"] for p in pts)
        last = pts[-1]
        print(f"{n}: max={mx:.2f}, latest={last['v']}({last['y']})")
    return by_country, rows, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — reveals the commodity price shock story over time
        - **Selection**: 6 major coal-producing/exporting economies with multi-decade data
        - **Time range**: 1990–2021 (latest available for all countries)
        - **Highlights**: 2008 spike visible in all countries simultaneously (global coal price shock);
          China peaked at 4.95% of GDP in 2008; sustained decline post-2011 as prices fell and
          renewables undermined coal's economic position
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
