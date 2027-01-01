import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import json
    import re
    from pathlib import Path
    return json, mo, re, Path


@app.cell
def _(mo):
    mo.md(
        """
        # Primary School Repeaters — Methodology

        Documents the data pipeline for viz-513: slope chart comparing
        primary school repetition rates 1990 vs 2016.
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
def _(data, re):
    by_country = {}
    for d in data:
        if d["value"] is not None and d["country"]:
            c = d["country"]
            if c not in by_country:
                by_country[c] = {"name": d["countryName"], "vals": {}}
            by_country[c]["vals"][d["year"]] = round(d["value"], 2)

    # Genuine 2-letter country codes, exclude aggregates
    genuine = {
        c: info for c, info in by_country.items()
        if re.match(r"^[A-Z]{2}$", c) and
        not any(kw in info["name"] for kw in [
            "income", "World", "Africa ", "Europe ", "Asia ", "America",
            "Pacific", "Caribbean", "HIPC", "IDA", "IBRD", "Sub-Saharan",
            "dividend", "states", "Middle East", "Euro area", "European Union",
            "OECD",
        ])
    }

    both = {
        c: (info["name"], info["vals"].get(1990), info["vals"].get(2016))
        for c, info in genuine.items()
        if 1990 in info["vals"] and 2016 in info["vals"]
    }

    print(f"Countries with 1990 + 2016 data: {len(both)}")
    sorted_both = sorted(both.items(), key=lambda x: -x[1][1])
    for c, (n, v90, v16) in sorted_both:
        print(f"  {n}: {v90:.1f}% -> {v16:.1f}%")
    return both, by_country, c, genuine, sorted_both


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — shows before/after for each country clearly
        - **Years**: 1990 vs 2016 (71 countries had both; 2017+ has fewer)
        - **Color**: By 2016 level — still-high rates marked warm, near-zero marked cool
        - **Highlight**: Central African Rep still at 22.6%; China and Korea reached 0%
        """
    )
    return


@app.cell
def _(json, both):
    chart_data = [
        {"n": n, "a": round(v90, 1), "b": round(v16, 1)}
        for c, (n, v90, v16) in sorted(both.items(), key=lambda x: -x[1][1])
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
