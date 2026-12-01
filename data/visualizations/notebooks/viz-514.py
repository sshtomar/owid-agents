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
        # Electricity from Oil Sources (1990–2024) — Methodology

        Documents the data pipeline behind viz-514: trend lines showing
        how oil's share of electricity generation changed across 9 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-ELC-PETR-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [p for p in data if p["value"] is not None]
    target = ["Japan","Iran, Islamic Rep.","Jordan","Dominican Republic","South Korea","Chile","China","Cyprus","Cuba"]
    names_map = {"Iran, Islamic Rep.": "Iran", "Korea, Rep.": "South Korea"}
    chart_data = []
    for c in target:
        cdata = {p["year"]: p["value"] for p in pts if p["countryName"] == c}
        if cdata:
            series = [round(cdata[y], 1) for y in range(1990, 2025) if y in cdata]
            n = names_map.get(c, c)
            if len(series) >= 15:
                chart_data.append({"n": n, "s": series, "y0": 1990})
                print(f"{n}: {series[0]:.1f}% -> {series[-1]:.1f}% ({len(series)} pts)")
    return chart_data, cdata, names_map, pts, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows trajectory and speed of transition
        - **Country selection**: Countries that illustrate three different stories:
          1. Fast exiters: Japan, South Korea, Jordan, Dominican Republic (dramatic decline)
          2. Slow exiters: Iran, Chile, China (moderate decline)
          3. Stuck: Cyprus, Cuba (remained dependent on oil)
        - **Story**: Most countries phased out oil-fired electricity as LNG, renewables, and
          interconnections became available. Island/isolated nations with no grid alternatives stayed stuck.
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
