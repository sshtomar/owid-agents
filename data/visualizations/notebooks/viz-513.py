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
        # Gender Inequality Index 2000 vs 2022 — Methodology

        Documents the data pipeline behind viz-513.
        Lower GII = less gender inequality = better outcome.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "owid--899527.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg = ["World", "Africa", "Asia", "Europe", "OECD", "income", "Arab",
           "Caribbean", "Latin", "Sub-Saharan", "East Asia", "Middle East",
           "North America", "South Asia", "developing", "region", "island", "states"]
    v2000, v2022 = {}, {}
    for pt in data:
        n, y, v = pt["countryName"], pt["year"], pt["value"]
        if any(kw.lower() in n.lower() for kw in agg) or v is None:
            continue
        if y == 2000:
            v2000[n] = v
        elif y == 2022:
            v2022[n] = v
    common = set(v2000) & set(v2022)
    print(f"Countries with 2000 and 2022 data: {len(common)}")
    return agg, common, v2000, v2022


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — compare GII 2000 vs 2022 (lower = better)
        - **Country selection**: High-GII countries showing big improvements (Morocco, Turkey, India),
          Yemen (worsened), and low-GII European leaders (Denmark, Norway, Germany)
        - **Color**: By improvement magnitude — green = improved most, red = little/no change
        - **Story**: Morocco dropped from 0.70 to 0.44 — one of the biggest improvements globally.
          Yemen went the wrong direction (0.805 → 0.820).
        """
    )
    return


@app.cell
def _(json, v2000, v2022):
    selected = [
        "Norway", "Denmark", "Switzerland", "Netherlands", "Germany",
        "South Korea", "United Kingdom", "China", "Turkey",
        "Brazil", "India", "Morocco", "Yemen"
    ]
    out = []
    for c in selected:
        if c in v2000 and c in v2022:
            out.append({"n": c, "a": round(v2000[c], 3), "b": round(v2022[c], 3)})
    out.sort(key=lambda x: -x["b"])
    print(json.dumps(out, separators=(",", ":")))
    return (out,)


if __name__ == "__main__":
    app.run()
