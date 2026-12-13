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
        # Foreign Reserves as Import Cover — Methodology

        Horizontal bar chart showing foreign exchange reserves measured in months of
        import coverage, using latest available data (2020–2024).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--FI-RES-TOTL-MO.json"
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
              "Fragility","Union","countries","Baltics","Saharan","Developed"]
    real = [p for p in data if p["value"] is not None and
            not any(k.lower() in p["countryName"].lower() for k in agg_kw)]
    from collections import defaultdict
    by_c = defaultdict(list)
    for p in real:
        by_c[p["countryName"]].append(p)
    all_latest = []
    for name, rows in by_c.items():
        rows.sort(key=lambda x: x["year"])
        recent = [r for r in rows if r["year"] >= 2020]
        if recent:
            all_latest.append({"n": name, "v": round(recent[-1]["value"], 2), "y": recent[-1]["year"]})
    all_latest.sort(key=lambda x: x["v"], reverse=True)
    print(f"Countries with 2020+ data: {len(all_latest)}")
    return all_latest, by_c, defaultdict, real


@app.cell
def _(all_latest, json):
    # Select: top 12 + bottom 9 that tell the story well
    exclude = ["Cayman Islands", "Curacao", "Equatorial Guinea"]
    filtered = [c for c in all_latest if c["n"] not in exclude]
    chart_data = filtered[:12] + [c for c in filtered[-15:] if c["v"] <= 2.5]
    chart_data.sort(key=lambda x: x["v"], reverse=True)
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — good for ranking many entities at a point in time
        - **Country selection**: top reserves holders + countries below IMF's 3-month minimum
        - **Reference line**: IMF recommends 3 months as minimum prudential buffer
        - **Color**: by months of cover — green (safe) to red (vulnerable)
        - **Key stories**:
          - Algeria and Israel hold 15+ months — Algeria from oil exports, Israel from tech
          - Japan and China hold 11–13 months despite large import bills
          - Most EU countries (Belgium, Ireland, Cyprus) hold <1 month — they rely on EU
            collective financial mechanisms and ECB facilities rather than self-insurance
          - Afghanistan's high reserves (2020) reflected IMF SDR allocations, since frozen
        """
    )
    return


if __name__ == "__main__":
    app.run()
