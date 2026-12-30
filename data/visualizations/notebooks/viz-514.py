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
    mo.md("# Primary School Enrollment 1990 vs 2024 -- Methodology")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "unesco--GER-1.json"
    raw = json.loads(dataset_path.read_text())
    data = raw["data"]
    print(f"Loaded {len(data)} data points")
    return data, raw


@app.cell
def _(data):
    country_data = {}
    for row in data:
        c = row["countryName"]
        if c not in country_data:
            country_data[c] = {}
        country_data[c][row["year"]] = row["value"]
    slope = []
    for c, years in country_data.items():
        v1990 = years.get(1990)
        v2024 = years.get(2024) or years.get(2023)
        if v1990 and v2024 and v1990 > 0 and v2024 > 0:
            slope.append({"n": c, "a": round(v1990, 1), "b": round(v2024, 1)})
    slope.sort(key=lambda x: x["a"])
    print(f"Countries: {len(slope)}")
    return (slope,)


@app.cell
def _(json, slope):
    # Select 20 diverse countries
    selected = [
        "Ethiopia", "Senegal", "Morocco", "Mozambique", "Bangladesh",
        "India", "Madagascar", "Zambia", "Egypt", "Romania",
        "Cameroon", "Italy", "France", "Nepal", "Sri Lanka",
        "Russia", "Ukraine", "Indonesia", "China", "Portugal"
    ]
    chart_data = [d for d in slope if d["n"] in selected]
    chart_data.sort(key=lambda x: x["a"])
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
