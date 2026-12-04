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
        # Anaemia in Pregnant Women — Methodology

        This notebook documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NUTRITION_ANAEMIA_PREGNANT_PREV.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Keep only 3-letter ISO country codes; exclude WHO regions and WB income groups
    def is_real_country(code):
        return (len(code) == 3 and code.isalpha() and
                code not in {"AFR", "AMR", "EUR", "EMR", "SEAR", "WPR"})

    real = [p for p in data if is_real_country(p["country"]) and p["value"] is not None]
    print(f"Filtered to {len(real)} country-level points")
    return (real,)


@app.cell
def _(real):
    # Latest value per country
    latest = {}
    for p in real:
        c = p["country"]
        if c not in latest or p["year"] > latest[c]["year"]:
            latest[c] = p
    items = sorted(latest.values(), key=lambda x: x["value"], reverse=True)
    top25 = items[:25]
    values = [p["value"] for p in top25]
    countries = [p["country"] for p in top25]
    years = [p["year"] for p in top25]
    print(f"Top 25 countries: {countries}")
    print(f"Value range: {min(values):.1f}% – {max(values):.1f}%")
    print(f"Survey year range: {min(years)}–{max(years)}")
    return countries, items, latest, top25, values, years


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — straightforward comparison of prevalence across countries
        - **Country selection**: Top 25 by most recent national survey value
        - **Color encoding**: Warm ramp by severity (>55% = accent red, grading to green for lower values)
        - **Story**: Over half of pregnant women in several West African nations are anaemic — a severe nutritional crisis linked to inadequate iron intake, malaria, and limited prenatal care
        """
    )
    return


@app.cell
def _(json, top25):
    iso3names = {
        "MLI": "Mali", "GAB": "Gabon", "BFA": "Burkina Faso", "CIV": "Cote d'Ivoire",
        "SEN": "Senegal", "SLE": "Sierra Leone", "GNB": "Guinea-Bissau", "CAF": "Cent. African Rep.",
        "COG": "Congo", "GHA": "Ghana", "SOM": "Somalia", "MDV": "Maldives", "TZA": "Tanzania",
        "LAO": "Laos", "IDN": "Indonesia", "KIR": "Kiribati", "ERI": "Eritrea", "SSD": "South Sudan",
        "ZMB": "Zambia", "BTN": "Bhutan", "UGA": "Uganda", "SDN": "Sudan", "TON": "Tonga",
        "NRU": "Nauru", "TLS": "Timor-Leste"
    }
    chart_data = [
        {"n": iso3names.get(p["country"], p["country"]), "v": round(p["value"], 1), "y": p["year"]}
        for p in top25
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
