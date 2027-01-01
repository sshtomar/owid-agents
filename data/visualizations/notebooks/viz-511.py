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
        # Health Expenditure per Capita PPP — Methodology

        Documents the data pipeline for viz-511: slope chart comparing
        current health expenditure per capita (PPP, international $) between 2000 and 2022.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-XPD-CHEX-PP-CD.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    import re

    by_country = {}
    for d in data:
        if d["value"] is not None and d["country"]:
            c = d["country"]
            if c not in by_country:
                by_country[c] = {"name": d["countryName"], "vals": {}}
            by_country[c]["vals"][d["year"]] = round(d["value"], 0)

    print(f"Total country entities: {len(by_country)}")
    return by_country, re


@app.cell
def _(by_country):
    # Select 19 individual countries spanning income spectrum
    targets = {
        "DE": "Germany", "AU": "Australia", "FR": "France", "JP": "Japan",
        "KR": "Korea, Rep.", "CU": "Cuba", "AR": "Argentina", "BR": "Brazil",
        "CO": "Colombia", "CN": "China", "EG": "Egypt", "ID": "Indonesia",
        "IN": "India", "GH": "Ghana", "KE": "Kenya", "BD": "Bangladesh",
        "TD": "Chad", "ET": "Ethiopia", "CD": "Congo, D.R.",
    }

    chart_data = []
    for code, name in targets.items():
        if code in by_country:
            vals = by_country[code]["vals"]
            v0 = vals.get(2000)
            v1 = vals.get(2022)
            if v0 and v1:
                chart_data.append({"n": name, "a": int(v0), "b": int(v1)})

    chart_data.sort(key=lambda x: -x["b"])
    print(f"Countries in chart: {len(chart_data)}")
    for r in chart_data:
        print(f"  {r['n']}: ${r['a']:,} -> ${r['b']:,}")
    return chart_data, code, name, targets, v0, v1, vals


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — best for comparing two time points across many entities
        - **Year selection**: 2000 (baseline) vs 2022 (latest with wide coverage)
        - **Country selection**: 19 countries spanning all income levels
        - **Color**: Warm palette by multiplier (ratio b/a); Korea went 7x while Ethiopia 4x
        - **Highlight**: Germany ($8,470) vs Congo DR ($56) — a 150x gap
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
