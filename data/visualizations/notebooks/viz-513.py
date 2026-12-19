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
        # Lifetime Maternal Death Risk -- Methodology

        Slope chart (log scale) showing lifetime risk of maternal death (1-in-X)
        from c.1990 to c.2020. Higher value = safer. Source: World Bank (SH.MMR.RISK).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, json):
    from collections import defaultdict
    by_country = defaultdict(dict)
    for row in data:
        cn = row["countryName"]
        skip_words = ["income", "region", "World", "Europe", "Asia", "Africa", "America",
                      "OECD", "Eastern", "Western", "Central", "Caribbean", "Pacific",
                      "Arab", "South Asia", "North America", "IDA", "IBRD", "demographic",
                      "Fragility", "Conflict", "Heavily", "Least", "Latin", "Sub-Saharan",
                      "island", "Other small"]
        if any(x in cn for x in skip_words):
            continue
        if row["value"] is not None:
            by_country[cn][row["year"]] = row["value"]

    result = []
    for c, ydict in by_country.items():
        yr_1990 = [y for y in sorted(ydict.keys()) if 1988 <= y <= 1992]
        yr_2020 = [y for y in sorted(ydict.keys()) if 2018 <= y <= 2023]
        if yr_1990 and yr_2020:
            a = int(ydict[max(yr_1990)])
            b = int(ydict[max(yr_2020)])
            result.append({"n": c, "a": a, "b": b})

    result.sort(key=lambda x: x["a"])
    sel = []
    sel += [r for r in result if r["a"] <= 30][:7]
    sel += [r for r in result if 30 < r["a"] <= 100][:5]
    sel += [r for r in result if 100 < r["a"] <= 500][:4]
    sel += [r for r in result if 500 < r["a"] <= 2000][:2]
    sel += [r for r in result if r["a"] > 2000][:3]

    for s in sel:
        print(f"{s['n']}: 1-in-{s['a']} -> 1-in-{s['b']}")
    print(json.dumps(sel, separators=(",", ":")))
    return (sel,)


if __name__ == "__main__":
    app.run()
