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
        # Net Energy Imports -- Methodology

        Trend lines for net energy imports (% of energy use) for major economies, 1990-2024.
        Positive = net importer; negative = net exporter. Source: World Bank (EG.IMP.CONS.ZS).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-IMP-CONS-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, json):
    from collections import defaultdict
    by_country = defaultdict(list)
    for row in data:
        if row["value"] is not None:
            by_country[row["countryName"]].append((row["year"], row["value"]))

    target = ["Japan", "Germany", "France", "United Kingdom", "Italy",
              "Korea, Rep.", "India", "China", "Brazil", "Canada", "Australia"]

    result = []
    for t in target:
        if t in by_country:
            pts = sorted(by_country[t])
            years = [p[0] for p in pts]
            values = [round(p[1], 1) for p in pts]
            result.append({"n": t, "y0": years[0], "s": values})

    result.sort(key=lambda x: x["s"][-1], reverse=True)
    for r in result:
        print(f"{r['n']}: {r['s'][0]}% -> {r['s'][-1]}%")
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


if __name__ == "__main__":
    app.run()
