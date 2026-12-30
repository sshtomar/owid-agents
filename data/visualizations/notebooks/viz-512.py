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
        # Lifetime Risk of Maternal Death -- Methodology

        Trend lines for 9 countries showing risk decline from 1990 to 2023.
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
    target_countries = [
        "Afghanistan", "Chad", "Ethiopia", "Bangladesh",
        "India", "Indonesia", "China", "Brazil", "Germany"
    ]
    country_data = {}
    for row in data:
        c = row["countryName"]
        if c in target_countries:
            if c not in country_data:
                country_data[c] = []
            country_data[c].append(row)
    for c, pts in country_data.items():
        pts_s = sorted(pts, key=lambda x: x["year"])
        print(f"{c}: {pts_s[0]['year']}={pts_s[0]['value']:.2f} ... {pts_s[-1]['year']}={pts_s[-1]['value']:.2f}")
    return (country_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines with endpoint labels
        - **Country selection**: 9 countries representing high-risk (Afghanistan, Chad, Ethiopia),
          fast-declining (Bangladesh, India), mid-tier (Indonesia, Brazil), and low-risk (China, Germany)
        - **Time range**: 1990-2023, 5-year steps for readability
        - **Color**: By 2023 endpoint risk level (warm = high remaining risk)
        """
    )
    return


@app.cell
def _(json, country_data):
    chart_data = []
    for cname, pts in sorted(country_data.items()):
        pts_s = sorted(pts, key=lambda x: x["year"])
        stepped = [p for p in pts_s if p["year"] >= 1990 and p["year"] % 5 == 0]
        latest = [p for p in pts_s if p["year"] == 2023]
        if latest:
            stepped.append(latest[0])
        if stepped:
            chart_data.append({
                "n": cname,
                "s": [round(p["value"], 2) for p in stepped],
                "y0": stepped[0]["year"],
                "step": 5
            })
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
