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
        # Total Foreign Exchange Reserves -- Methodology

        Trend lines for total foreign exchange reserves (trillions USD) 2000-2024
        for major holders. Source: World Bank (FI.RES.TOTL.CD).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--FI-RES-TOTL-CD.json"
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

    target = ["China", "Japan", "India", "Korea, Rep.", "Germany", "Brazil", "France", "Italy"]
    result = []
    for t in target:
        if t in by_country:
            pts = sorted(by_country[t])
            pts_2000 = [(y, v) for y, v in pts if y >= 2000]
            if pts_2000:
                years = [p[0] for p in pts_2000]
                values = [round(p[1] / 1e12, 3) for p in pts_2000]
                result.append({"n": t, "y0": years[0], "s": values})

    result.sort(key=lambda x: x["s"][-1], reverse=True)
    for r in result:
        print(f"{r['n']}: ${r['s'][0]:.3f}T -> ${r['s'][-1]:.3f}T")
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


if __name__ == "__main__":
    app.run()
