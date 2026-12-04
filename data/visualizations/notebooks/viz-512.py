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
        # Neonatal Mortality Rate 2024 — Methodology

        This notebook documents the data pipeline behind viz-512.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--WHOSIS_000003.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    def is_real_country(code):
        return len(code) == 3 and code.isalpha() and code not in {"AFR", "AMR", "EUR", "EMR", "SEAR", "WPR"}

    c2024 = [(p["country"], p["value"]) for p in data
             if p["year"] == 2024 and p["value"] is not None and is_real_country(p["country"])]
    c2024.sort(key=lambda x: x[1], reverse=True)
    print(f"Countries with 2024 data: {len(c2024)}")
    print(f"Top 5: {c2024[:5]}")
    print(f"Value range: {c2024[-1][1]:.1f} – {c2024[0][1]:.1f}")
    return (c2024,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — clear ranking of mortality burden
        - **Country selection**: Top 25 countries by 2024 neonatal mortality estimate
        - **Color encoding**: Warm ramp by severity
        - **Story**: South Sudan (39.5) and Nigeria (39.0) have neonatal mortality rates over 20x those of Japan (~0.8) or Finland (~1.5), reflecting stark gaps in skilled birth attendance and newborn care
        """
    )
    return


@app.cell
def _(json, c2024):
    iso3names = {
        "SSD": "South Sudan", "NGA": "Nigeria", "PAK": "Pakistan", "SOM": "Somalia",
        "ZWE": "Zimbabwe", "AFG": "Afghanistan", "LBR": "Liberia", "NER": "Niger",
        "GNB": "Guinea-Bissau", "DMA": "Dominica", "TCD": "Chad", "CAF": "Cent. African Rep.",
        "GIN": "Guinea", "LSO": "Lesotho", "SLE": "Sierra Leone", "MLI": "Mali",
        "CIV": "Cote d'Ivoire", "BEN": "Benin", "DJI": "Djibouti", "GNQ": "Eq. Guinea",
        "ETH": "Ethiopia", "MOZ": "Mozambique", "SWZ": "Eswatini", "CMR": "Cameroon",
        "BFA": "Burkina Faso"
    }
    top25 = c2024[:25]
    chart_data = [{"n": iso3names.get(c, c), "v": round(v, 1)} for c, v in top25]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
