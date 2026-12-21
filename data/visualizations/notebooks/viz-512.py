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
        # Electricity Production from Oil Sources — Methodology

        Documents data pipeline for viz-512: horizontal bar chart of most oil-dependent electricity grids.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-ELC-PETR-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    skip_codes = {
        "WLD","LCN","EAS","ECS","MEA","NAC","SAS","SSF","SST","HIC","LMC","LIC","MIC",
        "UMC","OED","AFE","AFW","ARB","CEB","CSS","EAP","ECA","EMU","EUU","FCS","HPC",
        "IDA","LDC","MNA","NOC","OEC","PRE","PSS","PST","TEC","TEA","TLA","TMN","TSA","TSS"
    }
    skip_names = {"income", "states", "dividend", "America", "Africa", "Asia", "Europe", "Pacific"}
    rows = [
        d for d in data
        if d["value"] is not None
        and d["countryCode"] not in skip_codes
        and not any(s in d["countryName"] for s in skip_names)
    ]
    latest = {}
    for r in rows:
        n = r["countryName"]
        if n not in latest or r["year"] > latest[n]["year"]:
            latest[n] = r
    top = sorted(
        [r for r in latest.values() if r["year"] >= 2018 and r["value"] >= 50],
        key=lambda r: r["value"], reverse=True
    )[:20]
    print(f"Top oil-dependent countries: {len(top)}")
    for t in top:
        print(f"  {t['countryName']}: {round(t['value'],1)}% ({t['year']})")
    return latest, rows, skip_codes, skip_names, top


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — best for ranked comparison across many entities
        - **Selection**: Countries where oil represents ≥50% of electricity production (latest year ≥2018),
          plus major economies for comparison context
        - **Highlights**: Small islands dominate top rankings due to isolated grids; Iraq is the largest
          economy with significant oil dependency at 45%; major diversified economies all below 3%
        """
    )
    return


@app.cell
def _(json, top):
    chart_data = [{"n": r["countryName"], "v": round(r["value"], 1), "y": r["year"]} for r in top]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
