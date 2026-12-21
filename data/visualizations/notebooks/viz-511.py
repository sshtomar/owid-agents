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
        # Nurses and Midwives per 1,000 People — Methodology

        This notebook documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MED-NUMW-P3.json"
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
    selected = {
        "Iceland","Finland","Australia","Germany","Canada","Japan",
        "Brazil","China","India","Bangladesh","Ethiopia","Chad"
    }
    rows = [
        d for d in data
        if d["value"] is not None
        and d["countryCode"] not in skip_codes
        and d["countryName"] in selected
        and d["year"] >= 2000
    ]
    print(f"Filtered rows: {len(rows)}")
    return rows, selected, skip_codes


@app.cell
def _(rows):
    by_country = {}
    for r in rows:
        n = r["countryName"]
        if n not in by_country:
            by_country[n] = []
        by_country[n].append({"y": r["year"], "v": round(r["value"], 1)})
    for pts in by_country.values():
        pts.sort(key=lambda p: p["y"])
    countries = sorted(by_country.keys())
    years = sorted(set(r["year"] for r in rows))
    vals = [r["value"] for r in rows]
    print(f"Countries: {len(countries)}, Year range: {years[0]}-{years[-1]}")
    print(f"Value range: {min(vals):.1f} - {max(vals):.1f}")
    return by_country, countries, years, vals


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows how nursing workforce has evolved over 20+ years
        - **Country selection**: Mix of high-income leaders (Iceland, Finland, Germany, Japan, Australia, Canada),
          emerging economies (China, Brazil), and low-income countries (India, Bangladesh, Ethiopia, Chad)
        - **Time range**: 2000–2023 — WHO data before 2000 is sparse for many countries
        - **Highlights**: 80x gap between Iceland (15.9) and Chad (0.2); China tripled from 1.0 to 3.7
        """
    )
    return


@app.cell
def _(json, by_country):
    chart_data = [{"n": n, "pts": pts} for n, pts in by_country.items()]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
