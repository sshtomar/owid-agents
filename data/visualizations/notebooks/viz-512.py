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
        # Human Development Index 1990 vs 2022 — Methodology

        Documents the data pipeline behind viz-512.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "owid--899531.json"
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
    v1990, v2022 = {}, {}
    for pt in data:
        n, y, v = pt["countryName"], pt["year"], pt["value"]
        if any(kw.lower() in n.lower() for kw in agg) or v is None:
            continue
        if y == 1990:
            v1990[n] = v
        elif y == 2022:
            v2022[n] = v
    common = set(v1990) & set(v2022)
    print(f"Countries with 1990 and 2022: {len(common)}")
    return agg, common, v1990, v2022


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — compare HDI 1990 vs 2022 across a diverse selection
        - **Country selection**: High improvers (China, Bangladesh, Myanmar, Turkey) + anchors (Norway, Germany)
          + still-low (Niger, Afghanistan)
        - **Color**: By improvement magnitude — warm for biggest jumps, cool for small changes
        - **Story**: China's 0.482 → 0.788 is the most dramatic rise; every country shown improved
        """
    )
    return


@app.cell
def _(json, v1990, v2022):
    selected = [
        "Norway", "Germany", "South Korea", "Turkey", "Thailand",
        "China", "Mexico", "Brazil", "Vietnam", "Morocco",
        "Bangladesh", "India", "Myanmar", "Uganda", "Afghanistan", "Niger"
    ]
    out = []
    for c in selected:
        if c in v1990 and c in v2022:
            out.append({"n": c, "a": round(v1990[c], 3), "b": round(v2022[c], 3)})
    out.sort(key=lambda x: -x["b"])
    print(json.dumps(out, separators=(",", ":")))
    return (out,)


if __name__ == "__main__":
    app.run()
