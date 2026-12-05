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
    # Primary School Enrollment 2000 vs. 2018 — Methodology

    Slope chart showing progress toward universal primary education,
    comparing net enrollment rates for 19 countries between 2000 and 2018.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-NENR.json"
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
    result = []
    for code, info in countries.items():
        name = info["name"]
        if any(kw.lower() in name.lower() for kw in agg_keywords):
            continue
        yrs = info["pts"]
        v2000 = yrs.get(2000) or yrs.get(2001)
        v2018 = yrs.get(2018) or yrs.get(2017) or yrs.get(2016)
        if v2000 and v2018:
            result.append({"n": name, "a": round(v2000, 1), "b": round(v2018, 1)})

    result.sort(key=lambda x: x["b"])
    low = result[:10]
    high = [r for r in result if r["b"] >= 97]
    selected = low + high
    selected = sorted({r["n"]: r for r in selected}.values(), key=lambda x: x["b"])
    print(f"Selected {len(selected)} countries")
    for r in selected:
        print(f"  {r['n']}: {r['a']} -> {r['b']}")
    return high, low, result, selected


@app.cell
def _(mo):
    mo.md("""
    ## Design Rationale

    - **Chart type**: Slope chart — shows two-endpoint progress directly
    - **Country selection**: Low-enrollment countries (telling the gap story) + high-achievers
    - **Time range**: 2000-2018 (data availability)
    - **Highlights**: Ethiopia went from 40% to 85%; Iran nearly reached 100%;
      Equatorial Guinea and Eritrea still lag; most rich countries are at 97-100%
    """)
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
