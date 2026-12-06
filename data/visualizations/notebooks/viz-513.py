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
        # Current Account Balance — Methodology

        Visualizes current account balance as % of GDP for 8 major economies
        using World Bank indicator BN.CAB.XOKA.GD.ZS (2000–2024).
        """
    )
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
    selected = ["Germany", "China", "Japan", "Korea, Rep.", "Italy",
                "India", "France", "Australia", "Brazil", "Canada"]
    by_country = {}
    for p in data:
        if p["value"] is not None and p["countryName"] in selected and p["year"] >= 2000:
            c = p["countryName"]
            if c not in by_country:
                by_country[c] = []
            by_country[c].append({"y": p["year"], "v": round(p["value"], 2)})
    for c, pts in by_country.items():
        pts.sort(key=lambda x: x["y"])
    print(f"Countries loaded: {list(by_country.keys())}")
    return by_country, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — time series comparison across 8 economies
        - **Selection**: 5 historically surplus (Germany, China, Japan, Korea, Italy) + 3 deficit (India, Australia, Brazil)
        - **Zero line**: prominent horizontal reference at 0% to separate surplus/deficit
        - **Color**: warm palette for surplus leaders, cool for deficit countries
        - **Highlights**: Germany's sustained +5–9% surplus, China's peak at +9.8% (2007) and decline, Australia's swing from -7.5% to +2.5%
        """
    )
    return


@app.cell
def _(json, by_country):
    series = [{"n": k.replace("Korea, Rep.", "Korea"), "pts": v} for k, v in by_country.items()]
    print(json.dumps(series, separators=(",", ":")))
    return (series,)


if __name__ == "__main__":
    app.run()
