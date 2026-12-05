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
    mo.md("""
    # Rise of the Services Economy 1980–2024 — Methodology

    Trend lines showing services sector value added (% of GDP) for 10 major economies.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-SRV-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [x for x in data if x["value"] is not None and x["value"] > 0]
    countries = {}
    for p in pts:
        code = p["country"]
        if code not in countries:
            countries[code] = {"name": p["countryName"], "pts": {}}
        countries[code]["pts"][p["year"]] = p["value"]
    print(f"Unique entities: {len(countries)}")
    return countries, pts


@app.cell
def _(countries):
    select_names = ["Japan", "France", "Germany", "Brazil", "Korea, Rep.", "China", "India",
                    "Australia", "Indonesia", "Ethiopia"]
    result = []
    for code, info in countries.items():
        if info["name"] in select_names:
            all_pts = [(y, round(v, 1)) for y, v in sorted(info["pts"].items()) if y >= 1980]
            if len(all_pts) > 15:
                result.append({"n": info["name"], "pts": [{"y": y, "v": v} for y, v in all_pts]})
    result.sort(key=lambda x: x["pts"][-1]["v"], reverse=True)
    print(f"Selected {len(result)} countries")
    for r in result:
        print(f"  {r['n']}: {r['pts'][0]['y']}={r['pts'][0]['v']}% -> {r['pts'][-1]['y']}={r['pts'][-1]['v']}%")
    return result, select_names


@app.cell
def _(mo):
    mo.md("""
    ## Design Rationale

    - **Chart type**: Trend lines — time series with many entities and hover isolation
    - **Country selection**: Spans income levels and regions; China's 22->57% rise is the story
    - **Time range**: 1980-2024 (some countries start later due to data availability)
    - **Highlights**: All economies trend upward; China had biggest absolute shift;
      rich countries already in 60-70% band; India and Indonesia still below 50%
    """)
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
