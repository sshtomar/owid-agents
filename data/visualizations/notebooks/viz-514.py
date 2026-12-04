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
        # Employer Share of Employment by Region — Methodology

        This notebook documents the data pipeline behind viz-514.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SL-EMP-MPYR-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    regions = [
        "Sub-Saharan Africa",
        "South Asia",
        "East Asia & Pacific",
        "Latin America & Caribbean",
        "Europe & Central Asia",
        "North America"
    ]
    result = {}
    for p in data:
        if p["countryName"] in regions and p["value"] is not None:
            if p["countryName"] not in result:
                result[p["countryName"]] = []
            result[p["countryName"]].append((p["year"], p["value"]))
    for region in regions:
        pts = sorted(result.get(region, []))
        if pts:
            print(f"{region}: {pts[0][0]}–{pts[-1][0]}, latest={pts[-1][1]:.2f}%")
    return (result,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Multi-line trend chart — shows diverging trajectories across world regions
        - **Region selection**: 6 World Bank standard regions with complete 1991–2024 series
        - **Story**: South Asia's employer share has tripled since 2010, tracking the formalization of India's economy; North America has halved as large-firm employment dominates; Sub-Saharan Africa remains highest, reflecting the prevalence of small informal businesses
        """
    )
    return


@app.cell
def _(json, result):
    regions = [
        "Sub-Saharan Africa", "Latin America & Caribbean",
        "Europe & Central Asia", "East Asia & Pacific",
        "North America", "South Asia"
    ]
    chart_data = []
    for region in regions:
        pts = sorted(result.get(region, []))
        chart_data.append({
            "n": region,
            "pts": [{"y": y, "v": round(v, 2)} for y, v in pts]
        })
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
