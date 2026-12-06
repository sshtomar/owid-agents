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
        # Primary School Repetition Rate — Methodology

        Visualizes grade repetition rates in primary school for 8 countries
        using World Bank indicator SE.PRM.REPT.ZS (1975–2018).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-REPT-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    selected = ["Congo, Rep.", "Cameroon", "Brazil", "Burkina Faso",
                "Algeria", "Indonesia", "India", "Germany"]
    by_country = {}
    for p in data:
        if p["value"] is not None and p["countryName"] in selected and p["year"] >= 1975:
            c = p["countryName"]
            if c not in by_country:
                by_country[c] = []
            by_country[c].append({"y": p["year"], "v": round(p["value"], 2)})
    for c, pts in by_country.items():
        pts.sort(key=lambda x: x["y"])
        print(f"{c}: {len(pts)} pts, range {pts[0]['y']}-{pts[-1]['y']}, {pts[0]['v']:.1f}% -> {pts[-1]['v']:.1f}%")
    return by_country, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — multi-country time series over 45 years
        - **Selection**: 3 high-rate countries (Congo, Cameroon, Brazil/Burkina) + 2 fast improvers (Indonesia, India) + 1 baseline (Germany)
        - **Color**: warm (high, slow progress) → cool (low or fast decline)
        - **Highlights**: Congo Rep. still at 20%+ despite decades of data; Indonesia fell from 11% to 1.3%; India near-zero by 2016
        """
    )
    return


@app.cell
def _(json, by_country):
    series = [{"n": k, "pts": v} for k, v in by_country.items()]
    print(json.dumps(series, separators=(",", ":")))
    return (series,)


if __name__ == "__main__":
    app.run()
