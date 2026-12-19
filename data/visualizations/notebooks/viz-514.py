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
        # TB Case Detection Rate by Income Group -- Methodology

        Trend lines for tuberculosis case detection rate (% of all forms) 2000-2024
        broken down by World Bank income group. Source: World Bank (SH.TBS.DTEC.ZS).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-TBS-DTEC-ZS.json"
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

    target = ["High income", "Upper middle income", "Lower middle income", "Low income"]
    result = []
    for t in target:
        if t in by_country:
            pts = sorted(by_country[t])
            years = [p[0] for p in pts]
            values = [round(p[1], 1) for p in pts]
            result.append({"n": t, "y0": years[0], "s": values})

    for r in result:
        print(f"{r['n']}: {r['s'][0]}% -> {r['s'][-1]}%")
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


if __name__ == "__main__":
    app.run()
