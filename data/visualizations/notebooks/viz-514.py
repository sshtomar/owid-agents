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
    # Hepatitis B Vaccination Coverage 2000–2023 — Methodology

    Sparkline grid showing HepB3 vaccination coverage (% of one-year-olds) for 43 countries.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-IMM-HEPB.json"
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
    target_yrs = list(range(2000, 2024))

    grid_data = []
    for code, info in countries.items():
        name = info["name"]
        if any(kw.lower() in name.lower() for kw in agg_keywords):
            continue
        yrs = info["pts"]
        series = [round(yrs[y], 1) if y in yrs else None for y in target_yrs]
        valid = [v for v in series if v is not None]
        if len(valid) >= 15:
            filled = series[:]
            for i in range(len(filled)):
                if filled[i] is None:
                    prev = next((filled[j] for j in range(i-1, -1, -1) if filled[j] is not None), None)
                    nxt = next((filled[j] for j in range(i+1, len(filled)) if filled[j] is not None), None)
                    if prev is not None and nxt is not None:
                        filled[i] = round((prev + nxt) / 2, 1)
                    elif prev is not None:
                        filled[i] = prev
                    elif nxt is not None:
                        filled[i] = nxt
            grid_data.append({
                "n": name, "s": filled, "e": filled[0], "l": filled[-1], "y0": 2000
            })

    grid_data.sort(key=lambda x: x["l"] or 0, reverse=True)
    selected = grid_data[:48]
    print(f"Grid entries: {len(selected)}")
    values = [d["l"] for d in selected]
    print(f"2023 coverage range: {min(values)}% - {max(values)}%")
    return grid_data, selected, target_yrs, values


@app.cell
def _(mo):
    mo.md("""
    ## Design Rationale

    - **Chart type**: Sparkline grid — compact overview of many trajectories
    - **Country selection**: 48 countries, sorted by 2023 coverage (highest first)
    - **Time range**: 2000-2023 (annual)
    - **Highlights**: Bangladesh went from 5% to 97% — remarkable expansion;
      France started at 26% (late adopter) but reached 96%; a 90% dashed threshold line
      helps identify countries that crossed the WHO recommended coverage target
    - **Color**: End-value colored: green >=90%, amber 70-89%, red <70%
    """)
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected[:5], separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
