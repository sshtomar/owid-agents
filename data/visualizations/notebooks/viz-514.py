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
    mo.md("# Current Account Balance: 2000 vs. 2024 — Methodology\n\nDocuments data pipeline for viz-514.")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--BN-CAB-XOKA-GD-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    major = {"Germany","Japan","China","Argentina","Italy","France","Canada","India","Australia","Brazil"}
    rows_2000 = {r["countryName"]: r for r in data if r["countryName"] in major and r["year"] == 2000 and r["value"] is not None}
    rows_recent = {}
    for r in data:
        if r["countryName"] in major and r["year"] >= 2020 and r["value"] is not None:
            if r["countryName"] not in rows_recent or r["year"] > rows_recent[r["countryName"]]["year"]:
                rows_recent[r["countryName"]] = r
    slope = []
    for n in major:
        if n in rows_2000 and n in rows_recent:
            a = round(rows_2000[n]["value"], 1)
            b = round(rows_recent[n]["value"], 1)
            slope.append({"n": n, "a": a, "b": b, "y": rows_recent[n]["year"]})
    slope.sort(key=lambda d: d["b"], reverse=True)
    for s in slope:
        print(f"{s['n']}: {s['a']} → {s['b']} ({s['y']}), change: {round(s['b']-s['a'],1)}")
    return major, rows_2000, rows_recent, slope


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — ideal for before/after comparison across many countries
        - **Selection**: 10 major economies with complete data for 2000 and 2024
        - **Highlights**: Germany's swing from -1.8% deficit to +5.8% surplus is the largest shift;
          Brazil and Australia are persistent deficit countries; Japan's surplus narrowed but remains strong
        """
    )
    return


@app.cell
def _(json, slope):
    print(json.dumps(slope, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
