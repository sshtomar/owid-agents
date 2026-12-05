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
    # Current Account Balance 2000 vs. 2022 — Methodology

    Slope chart comparing current account balance (% of GDP) for 25 countries
    between 2000 and 2022.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--BN-CAB-XOKA-GD-ZS.json"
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
        "Azerbaijan", "Guyana", "Denmark", "Germany", "China", "Israel", "Japan",
        "Korea, Rep.", "Australia", "Canada", "Argentina", "France", "Italy", "Iceland",
        "Brazil", "India", "Finland", "Estonia", "Bangladesh", "Czechia", "Colombia",
        "Jordan", "Hungary", "Chile", "Greece"
    ]

    result = []
    for code, info in countries.items():
        name = info["name"]
        if any(kw.lower() in name.lower() for kw in agg_keywords):
            continue
        if name in select_names:
            yrs = info["pts"]
            v2000 = yrs.get(2000) or yrs.get(2001)
            v2022 = yrs.get(2022) or yrs.get(2021)
            if v2000 and v2022:
                result.append({"n": name, "a": round(v2000, 1), "b": round(v2022, 1)})

    result.sort(key=lambda x: x["b"], reverse=True)
    print(f"Selected {len(result)} countries")
    for r in result:
        chg = r["b"] - r["a"]
        print(f"  {r['n']}: {r['a']:+.1f} -> {r['b']:+.1f} ({chg:+.1f}pp)")
    return result, select_names


@app.cell
def _(mo):
    mo.md("""
    ## Design Rationale

    - **Chart type**: Slope chart — before/after comparison for many entities
    - **Country selection**: Mix of surplus earners, deficit nations, notable transformers
    - **Time range**: 2000-2022
    - **Highlights**: Azerbaijan and Guyana transformed by oil/gas discoveries;
      Finland turned from +8% to -3% (Nokia decline + aging population);
      Iceland recovered from -10% (2008 crisis) to -2%
    - **Color**: >5pp improvement = green; >5pp worsening = red; stable = amber
    """)
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
