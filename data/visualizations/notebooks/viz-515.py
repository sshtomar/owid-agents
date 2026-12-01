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
        # Part-Time Employment (2000 vs 2024) — Methodology

        Documents the data pipeline behind viz-515: slope chart showing
        how part-time employment's share of total employment shifted across 10 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SL-TLF-PART-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [p for p in data if p["value"] is not None]
    target = ["Austria","Germany","Korea, Rep.","Italy","Ireland","France","Denmark","Chile","Hungary","Canada"]
    names_map = {"Korea, Rep.": "South Korea"}
    results = []
    for c in target:
        cdata = {p["year"]: p["value"] for p in pts if p["countryName"] == c}
        y2000 = cdata.get(2000) or cdata.get(2001) or cdata.get(1999)
        y2024 = cdata.get(2024) or cdata.get(2023) or cdata.get(2022)
        if y2000 and y2024:
            n = names_map.get(c, c)
            results.append({"n": n, "a": round(y2000, 1), "b": round(y2024, 1)})
            print(f"{n}: {y2000:.1f}% -> {y2024:.1f}% ({y2024-y2000:+.1f}pp)")
    return cdata, names_map, pts, results, target, y2000, y2024


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — clearly contrasts 2000 vs 2024 for each country
        - **Country selection**: European economies plus Chile and South Korea for geographic diversity
        - **Color encoding**: Magnitude of increase (orange = dramatic rise, green = stable/decline)
        - **Story**: Austria and Germany nearly doubled part-time rates as labor market flexibility
          policies expanded. South Korea's rise reflects changing work norms and gig economy growth.
          Denmark was already high and remained stable — it has long had flexible labor markets.
        """
    )
    return


@app.cell
def _(json, results):
    print(json.dumps(results, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
