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
        # Services as % of GDP (2000 vs 2023) — Methodology

        Documents the data pipeline behind viz-512: slope chart showing
        how the service sector's share of GDP changed across 12 economies.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-SRV-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [p for p in data if p["value"] is not None]
    target = ["China","India","Korea, Rep.","Germany","Japan","Brazil","France","Indonesia","Egypt, Arab Rep.","Ethiopia","Bangladesh","Argentina"]
    names_map = {"Korea, Rep.": "South Korea", "Egypt, Arab Rep.": "Egypt"}
    results = []
    for c in target:
        cdata = {p["year"]: p["value"] for p in pts if p["countryName"] == c}
        y2000 = cdata.get(2000)
        y2023 = cdata.get(2023) or cdata.get(2022) or cdata.get(2024)
        if y2000 and y2023:
            n = names_map.get(c, c)
            results.append({"n": n, "a": round(y2000, 1), "b": round(y2023, 1)})
            print(f"{n}: {y2000:.1f}% -> {y2023:.1f}% ({y2023-y2000:+.1f}pp)")
    return cdata, names_map, pts, results, target, y2000, y2023


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — clearly shows change between two points
        - **Year selection**: 2000 (pre-globalization peak) and 2023 (most recent complete year)
        - **Country selection**: covers manufacturing exporters, service-led rich nations, and
          lower-income economies still building their service sectors
        - **Story**: China's shift is the most dramatic (+16pp in 23 years); rich nations continued
          creeping higher; Argentina declined amid economic crises
        """
    )
    return


@app.cell
def _(json, results):
    print(json.dumps(results, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
