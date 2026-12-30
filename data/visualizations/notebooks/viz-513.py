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
    mo.md("# Fish Species Threatened by Country -- Methodology")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-FSH-THRD-NO.json"
    raw = json.loads(dataset_path.read_text())
    data = raw["data"]
    print(f"Loaded {len(data)} data points")
    return data, raw


@app.cell
def _(data):
    skip_patterns = [
        "world", "africa", "asia", "europe", "america", "middle east",
        "pacific", "caribbean", "oecd", "income", "dividend", "ida", "ibrd",
        "fragil", "demographic", "atlantic", "oceania", "east asia",
        "sub-saharan", "latin", "south asia", "developing", "states",
        "heavily", "least developed", "euro area", "other small",
    ]
    best = {}
    for row in data:
        c = row["countryName"]
        if any(p in c.lower() for p in skip_patterns):
            continue
        if c not in best or row["year"] > best[c]["year"]:
            best[c] = row
    result = [(c, r["value"]) for c, r in best.items() if r["value"] is not None]
    result.sort(key=lambda x: -x[1])
    print(f"Countries: {len(result)}, Top: {result[0]}, Bottom: {result[-1]}")
    return (result,)


@app.cell
def _(json, result):
    chart_data = [{"n": c, "v": int(v)} for c, v in result[:20]]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
