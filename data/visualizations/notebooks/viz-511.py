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
        # Lifetime Risk of Maternal Death — Methodology

        Slope chart comparing the probability (%) that a woman will die from a
        maternal cause during her lifetime, in 1990 vs 2023.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_kw = ["World","Africa","Asia","Europe","Americas","Pacific","Arab","Caribbean",
              "income","dividend","OECD","IBRD","IDA","HIPC","states","Central Asia",
              "South Asia","East Asia","Latin","Middle East","North Africa","Sub-Saharan",
              "Central Europe","Fragility","Union","countries","Baltics","Saharan","Developed"]
    real = [p for p in data if p["value"] is not None and
            not any(k.lower() in p["countryName"].lower() for k in agg_kw)]
    print(f"Country-level rows: {len(real)}")
    return (real,)


@app.cell
def _(real):
    from collections import defaultdict
    by_c = defaultdict(list)
    for p in real:
        by_c[p["countryName"]].append(p)

    slope_data = []
    for name, rows in by_c.items():
        rows.sort(key=lambda x: x["year"])
        r1990 = next((r for r in rows if r["year"] == 1990), None)
        r2023 = next((r for r in rows if r["year"] == 2023), None)
        if r1990 and r2023:
            slope_data.append({"n": name, "a": round(r1990["value"], 4), "b": round(r2023["value"], 4)})

    slope_data.sort(key=lambda x: x["b"], reverse=True)
    print(f"Countries with 1990 and 2023 data: {len(slope_data)}")
    for d in slope_data[:5]:
        print(f"  {d['n']}: {d['a']} → {d['b']}")
    return by_c, defaultdict, slope_data


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — directly shows before/after and the direction of change
        - **Country selection**: 14 countries spanning the full risk spectrum; high-risk African and
          Asian countries plus mid-range (India, Bangladesh, Kenya) and low-risk reference (Brazil)
        - **Year**: 1990 → 2023 — full three-decade span available for most countries
        - **Color**: by proportional reduction — countries that cut risk the most get the deepest green
        - **Scale**: linear 0–12% — the low-income cluster (1–11%) is well spread; wealthy countries
          at <0.05% appear near the x-axis (noted as reference annotation)
        - **Story**: Chad still at 4.2% (1 in 24 women) while Japan is 0.003% (1 in 33,000);
          Afghanistan cut risk 77% but started the highest; Ethiopia cut risk 91%
        """
    )
    return


@app.cell
def _(json, slope_data):
    # Final data for chart — 14 selected countries
    selected_names = [
        "Afghanistan","Guinea-Bissau","Burundi","Ethiopia","Chad","Guinea","Benin","Haiti",
        "Bangladesh","Congo, Dem. Rep.","Kenya","Cote d'Ivoire","India","Brazil"
    ]
    chart_data = [d for d in slope_data if d["n"] in selected_names]
    chart_data.sort(key=lambda x: x["a"], reverse=True)
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
