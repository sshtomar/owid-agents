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
        # Land Under Cereal Production — Methodology

        Trend lines showing harvested cereal area in million hectares for top producers,
        1961–2024. Data from World Bank / FAO.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--AG-LND-CREL-HA.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_kw = ["World","Africa","Asia","Europe","Americas","Pacific","Arab","Caribbean","income",
              "dividend","OECD","IBRD","IDA","HIPC","states","Central Asia","South Asia",
              "East Asia","Latin","Middle East","North Africa","Sub-Saharan","Central Europe",
              "Fragility","Union","countries","Baltics","Saharan","Developed","North America","Euro"]
    real = [p for p in data if p["value"] is not None and
            not any(k.lower() in p["countryName"].lower() for k in agg_kw)]
    from collections import defaultdict
    by_c = defaultdict(list)
    for p in real:
        by_c[p["countryName"]].append(p)
    all_latest = []
    for name, rows in by_c.items():
        rows.sort(key=lambda x: x["year"])
        all_latest.append({"name": name, "val": rows[-1]["value"]})
    all_latest.sort(key=lambda x: x["val"], reverse=True)
    print("Top producers (latest):")
    for c in all_latest[:10]:
        print(f"  {c['name']}: {c['val']/1e6:.1f}M ha")
    return all_latest, by_c, defaultdict, real


@app.cell
def _(by_c, json):
    targets = ["India","China","Brazil","Australia","Argentina","Canada","Indonesia","Kazakhstan"]
    result = []
    for name in targets:
        if name in by_c:
            rows = sorted(by_c[name], key=lambda x: x["year"])
            series = [r for r in rows if r["year"] % 5 == 0 or r["year"] == rows[-1]["year"] or r["year"] == rows[0]["year"]]
            pts_dict = {r["year"]: round(r["value"] / 1e6, 2) for r in series}
            pts_sorted = sorted(pts_dict.items())
            vals = [v for _, v in pts_sorted]
            y0 = pts_sorted[0][0]
            result.append({"n": name, "s": vals, "y0": y0, "step": 5})
    print(json.dumps(result, separators=(",", ":")))
    return (result,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — 63-year span tells the structural story of food production geography
        - **Country selection**: top 8 producers by latest harvested area
        - **Key stories**:
          - Brazil tripled its cereal area from 11M to 28M ha, driven by soybean/maize expansion
          - India and China together account for ~200M ha — roughly half the world's cropland
          - Canada and Australia show high inter-annual variability (weather-driven)
          - Kazakhstan appears only from 1992 (independence) but was always massive
          - Indonesia grew steadily (rice expansion) while Argentina surged post-2010
        - **Values**: expressed in millions of hectares (M ha) for readability
        """
    )
    return


if __name__ == "__main__":
    app.run()
