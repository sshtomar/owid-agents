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
        # Compulsory Education Duration Changes — Methodology

        This notebook documents the data pipeline behind viz-515.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-COM-DURS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    region_keywords = [
        "income", "states", "dividend", "Heavily", "Least", "IDA", "Post-", "Pre-",
        "Early-", "Late-", "Euro area", "Arab", "Caribbean", "Central", "East",
        "South", "Middle", "Sub-", "North", "Europe", "Africa", "Asia", "Pacific",
        "America", "World", "OECD", "Fragility", "Conflict", "demographic"
    ]

    def is_country(name):
        return not any(kw.lower() in name.lower() for kw in region_keywords)

    c98 = {p["countryName"]: int(p["value"]) for p in data
           if p["year"] == 1998 and p["value"] is not None and is_country(p["countryName"])}
    c24 = {p["countryName"]: int(p["value"]) for p in data
           if p["year"] == 2024 and p["value"] is not None and is_country(p["countryName"])}

    both = [(n, c98[n], c24[n]) for n in c98 if n in c24]
    changed = sorted([(n, a, b) for n, a, b in both if b - a >= 2],
                     key=lambda x: x[2] - x[1], reverse=True)
    print(f"Countries with 2+ year increase: {len(changed)}")
    for n, a, b in changed:
        print(f"  {n}: {a} → {b} (+{b-a})")
    return (changed,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — clearly shows each country's shift from 1998 to 2024
        - **Country selection**: Countries that increased compulsory education by 2+ years; this filters to 25 meaningful changes
        - **Color encoding**: Warm-ramp by magnitude of increase (+6 = red, +3 = green)
        - **Story**: Latin America drove the biggest policy expansions — Bolivia, Brazil, Dominican Republic and El Salvador each added 6 mandatory school years. Angola jumped from 4 to 10 years, the largest absolute increase globally.
        """
    )
    return


@app.cell
def _(json, changed):
    name_map = {"Iran, Islamic Rep.": "Iran", "Dominican Republic": "Dominican Rep."}
    chart_data = [{"n": name_map.get(n, n), "a": a, "b": b} for n, a, b in changed[:25]]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
