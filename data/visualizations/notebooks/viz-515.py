import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import json
    import re
    from pathlib import Path
    return json, mo, re, Path


@app.cell
def _(mo):
    mo.md(
        """
        # Urban Basic Water Services — Methodology

        Documents the data pipeline for viz-515: slope chart comparing
        urban access to basic drinking water 2000 vs 2022.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-H2O-BASW-UR-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, re):
    by_country = {}
    for d in data:
        if d["value"] is not None and d["country"]:
            c = d["country"]
            if c not in by_country:
                by_country[c] = {"name": d["countryName"], "vals": {}}
            by_country[c]["vals"][d["year"]] = round(d["value"], 1)

    name_fixes = {
        "Congo, Dem. Rep.": "DR Congo",
        "Gambia, The": "Gambia",
        "Central African Republic": "Central Afr. Rep.",
        "Bosnia and Herzegovina": "Bosnia & Herz.",
    }

    genuine = {}
    for c, info in by_country.items():
        if (2000 in info["vals"] and 2022 in info["vals"] and
                re.match(r"^[A-Z]{2}$", c) and
                not any(kw in info["name"] for kw in [
                    "income", "World", "Saharan", "Asia", "America",
                    "Pacific", "Caribbean", "HIPC", "IDA", "IBRD",
                    "dividend", "states", "Middle East", "Fragility",
                    "Eastern and Southern", "Western and Central",
                    "UN classification",
                ])):
            name = name_fixes.get(info["name"], info["name"])
            genuine[c] = {"name": name, "v0": info["vals"][2000], "v1": info["vals"][2022]}

    low_access = {c: v for c, v in genuine.items() if v["v1"] < 96}
    sorted_la = sorted(low_access.items(), key=lambda x: x[1]["v1"])

    print(f"Countries with <96% in 2022: {len(sorted_la)}")
    for c, v in sorted_la:
        print(f"  {v['name']}: {v['v0']:.1f}% -> {v['v1']:.1f}%")
    return by_country, c, genuine, low_access, name_fixes, sorted_la, v


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — shows direction of change clearly
        - **Subset**: Countries with <96% in 2022 — the remaining gap countries
        - **Color**: Diverging — red for decline, green for improvement
        - **Anomalies**: Central African Republic collapsed from 83% to 48% — civil conflict effect
        - **Progress**: Angola (+22pp), Cambodia (+13pp), Kiribati (+16pp) are standouts
        """
    )
    return


@app.cell
def _(json, sorted_la):
    chart_data = [
        {"n": v["name"], "a": v["v0"], "b": v["v1"]}
        for c, v in sorted_la
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
