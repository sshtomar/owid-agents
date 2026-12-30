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
        # Births by Caesarean Section -- Methodology

        Global variation in C-section rates: top 20 and bottom 20 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--WHS4_115.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Use most recent data point per country
    best = {}
    for row in data:
        c = row["country"]
        if c not in best or row["year"] > best[c]["year"]:
            best[c] = row
    filtered = [v for v in best.values() if v["value"] is not None]
    filtered.sort(key=lambda x: -x["value"])
    print(f"Countries: {len(filtered)}, Range: {filtered[-1]['value']:.1f} - {filtered[0]['value']:.1f}%")
    return (filtered,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart sorted by value
        - **Selection**: Top 20 (highest C-section rates) and bottom 20 (lowest)
        - **Story**: Extreme variation from <2% in Chad/Niger to >55% in Dominican Republic/Brazil
        - **Reference**: WHO recommended range 10–15%
        """
    )
    return


@app.cell
def _(json, filtered):
    country_names = {
        "DOM": "Dominican Rep.", "CYP": "Cyprus", "BRA": "Brazil", "EGY": "Egypt",
        "CHL": "Chile", "ECU": "Ecuador", "TUR": "Turkey", "LBN": "Lebanon",
        "PRY": "Paraguay", "COL": "Colombia", "IRN": "Iran", "MUS": "Mauritius",
        "GEO": "Georgia", "MDV": "Maldives", "MEX": "Mexico", "CUB": "Cuba",
        "ROU": "Romania", "URY": "Uruguay", "BGR": "Bulgaria", "KOR": "South Korea",
        "TCD": "Chad", "NER": "Niger", "TLS": "Timor-Leste", "ETH": "Ethiopia",
        "MDG": "Madagascar", "MLI": "Mali", "GMB": "Gambia", "CMR": "Cameroon",
        "AFG": "Afghanistan", "NGA": "Nigeria", "ERI": "Eritrea", "SLE": "Sierra Leone",
        "GIN": "Guinea", "CIV": "Cote d'Ivoire", "BFA": "Burkina Faso", "LAO": "Laos",
        "AGO": "Angola", "GNB": "Guinea-Bissau", "LBR": "Liberia", "MOZ": "Mozambique",
    }
    chart_data = [
        {"n": country_names.get(r["country"], r["country"]), "v": round(r["value"], 1)}
        for r in (filtered[:20] + filtered[-20:])
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
