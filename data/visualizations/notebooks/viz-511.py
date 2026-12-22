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
        # Solar and Wind Share of Electricity — Methodology

        Documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "owid--1134941.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    sel_countries = [
        "Denmark", "Portugal", "Netherlands", "Germany", "Spain",
        "United Kingdom", "Chile", "Australia", "Brazil", "China",
        "United States", "India"
    ]
    series_by_country = {}
    for pt in data:
        n = pt["countryName"]
        y = pt["year"]
        v = pt["value"]
        if n in sel_countries and v is not None and 2000 <= y <= 2024:
            series_by_country.setdefault(n, {})[y] = v
    print(f"Countries with data: {len(series_by_country)}")
    return sel_countries, series_by_country


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — time series comparison across 12 countries 2000-2024
        - **Country selection**: Frontrunners (Denmark, Portugal, Germany) + large economies (US, China, India)
          + fast-emerging (Chile, Brazil)
        - **Story**: Solar and wind went from <2% to 69% in Denmark in 24 years; even China reached 18%
        - **Highlights**: Steep S-curve adoption visible in almost every country post-2010
        """
    )
    return


@app.cell
def _(json, sel_countries, series_by_country):
    result = []
    for country in sel_countries:
        if country not in series_by_country:
            continue
        series = series_by_country[country]
        pts = [{"y": y, "v": round(series[y], 2)} for y in sorted(series.keys())]
        result.append({"n": country, "pts": pts})
    result.sort(key=lambda x: -x["pts"][-1]["v"])
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


if __name__ == "__main__":
    app.run()
