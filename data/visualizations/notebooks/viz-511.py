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
        # Primary School Net Enrollment Rate -- Methodology

        Slope chart comparing primary school net enrollment rate (~1990 vs ~2015)
        for countries that had incomplete coverage in 1990. Source: World Bank (SE.PRM.TENR).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-TENR.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    from collections import defaultdict
    by_country = defaultdict(dict)
    for row in data:
        if row["value"] is not None:
            by_country[row["countryName"]][row["year"]] = row["value"]

    result = []
    for c, ydict in by_country.items():
        skip_words = ["income", "region", "World", "Europe", "Asia", "Africa", "America",
                      "OECD", "Euro", "Eastern", "Western", "Central", "Caribbean",
                      "Pacific", "Arab", "IDA", "IBRD", "demographic", "Fragility",
                      "Conflict", "Heavily", "Least", "Latin", "Sub-Saharan", "island"]
        if any(x in c for x in skip_words):
            continue
        yr_early = [y for y in sorted(ydict.keys()) if 1988 <= y <= 1992]
        yr_late = [y for y in sorted(ydict.keys()) if 2012 <= y <= 2018]
        if yr_early and yr_late:
            a = round(ydict[max(yr_early)], 1)
            b = round(ydict[max(yr_late)], 1)
            if a < 95:
                result.append({"n": c, "a": a, "b": b})

    result.sort(key=lambda x: x["a"])
    print(f"Countries for slope chart: {len(result)}")
    for r in result:
        print(f"  {r['n']}: {r['a']} -> {r['b']}")
    return (result,)


@app.cell
def _(json, result):
    # Final data export
    chart_data = result
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
