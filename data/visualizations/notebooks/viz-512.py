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
        # Energy Import Dependence — Methodology

        Trend lines showing net energy imports as a share of energy consumption (%)
        for 12 major economies, 1990–2024. Positive = net importer; negative = net exporter.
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
def _(data):
    agg_kw = ["World","Africa","Americas","Pacific","Arab","Caribbean","income","dividend",
              "OECD","IBRD","IDA","HIPC","Central Asia","South Asia","East Asia","Latin",
              "Middle East","North Africa","Sub-Saharan","Central Europe","Fragility",
              "Union","Saharan","Developed","North America","Other small","Small states"]
    real = [p for p in data if p["value"] is not None and
            not any(k.lower() in p["countryName"].lower() for k in agg_kw)]
    from collections import defaultdict
    by_c = defaultdict(list)
    for p in real:
        by_c[p["countryName"]].append(p)
    print(f"Countries: {len(by_c)}")
    return by_c, defaultdict, real


@app.cell
def _(by_c, json):
    targets = ["Belgium","Japan","Korea, Rep.","Italy","Germany","France","Czechia","India","China","Denmark","Israel","Algeria"]
    result = []
    for t in targets:
        if t in by_c:
            rows = sorted(by_c[t], key=lambda x: x["year"])
            series = [r for r in rows if 1990 <= r["year"] <= 2024 and r["year"] % 2 == 0]
            last = [r for r in rows if r["year"] == 2024]
            if not last:
                last = [rows[-1]]
            all_pts = {r["year"]: round(r["value"], 1) for r in series + last}
            pts_sorted = sorted(all_pts.items())
            vals = [v for _, v in pts_sorted]
            y0 = pts_sorted[0][0]
            result.append({"n": t, "s": vals, "y0": y0, "step": 2})
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows trajectory over 34 years, not just endpoints
        - **Country selection**: mix of heavy importers (Japan, Korea, Italy), medium (Germany, France),
          rising importers (India, China, Czechia), and notable stories (Denmark's North Sea peak and
          decline, Israel's offshore gas transformation, Algeria as OPEC exporter)
        - **Key stories**:
          - Israel dropped from 100% import-dependent to near self-sufficient (offshore gas)
          - Germany has steadily increased dependence despite Energiewende
          - Denmark peaked as oil exporter in 2004 then exhausted reserves
          - China flipped from exporter to 24% importer as economy grew
          - India's rising import bill as growth accelerates
        """
    )
    return


if __name__ == "__main__":
    app.run()
