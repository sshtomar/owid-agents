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
    # Suicide Mortality Rate 2000 vs. 2019 — Methodology

    Slope chart comparing suicide mortality rates (per 100,000 population) across
    22 countries between 2000 and 2019.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-STA-SUIC-P5.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [x for x in data if x["value"] is not None]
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
    agg_keywords = ["World", "income", "dividend", "IBRD", "IDA", "Asia", "Africa", "Europe",
                    "America", "Arab", "OECD", "Pacific", "Caribbean", "fragile", "Euro",
                    "states", "&", "countries", "Sub-"]
    select_names = [
        "Korea, Rep.", "Eswatini", "Guyana", "Kazakhstan", "Belgium", "Belarus",
        "Hungary", "Japan", "Estonia", "France", "Croatia", "Austria", "Finland",
        "Australia", "India", "Canada", "Germany", "China", "Brazil", "Indonesia",
        "Egypt, Arab Rep.", "Jordan"
    ]
    result = []
    for code, info in countries.items():
        if info["name"] in select_names and 2000 in info["pts"] and 2019 in info["pts"]:
            result.append({
                "n": info["name"],
                "a": round(info["pts"][2000], 1),
                "b": round(info["pts"][2019], 1)
            })
    result.sort(key=lambda x: x["b"], reverse=True)
    print(f"Selected {len(result)} countries")
    for r in result:
        print(f"  {r['n']}: {r['a']} -> {r['b']}")
    return result, select_names


@app.cell
def _(mo):
    mo.md("""
    ## Design Rationale

    - **Chart type**: Slope chart — ideal for two-point before/after comparisons across many entities
    - **Country selection**: Mix of high-rate countries and notable changers; recognizable nations
    - **Time range**: 2000-2019 (pre-COVID baseline, 20-year arc)
    - **Highlights**: European countries (Belarus, Hungary, Estonia) dramatically reduced rates;
      South Korea almost doubled from 15 to 28; Egypt/Jordan remain very low
    - **Color**: Improvement = green shades; worsening = orange/red; neutral = yellow
    """)
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
