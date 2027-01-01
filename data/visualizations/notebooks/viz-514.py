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
        # Poverty Gap at $3/Day — Methodology

        Documents the data pipeline for viz-514: slope chart showing the poverty gap
        (depth of poverty) from early 1990s to ~2020.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SI-POV-GAPS.json"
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

    def get_near_year(vals, target_yr, window=4):
        for dy in range(window + 1):
            for sign in [0, 1, -1]:
                yr = target_yr + sign * dy
                if yr in vals:
                    return yr, vals[yr]
        return None, None

    genuine = {
        c: info for c, info in by_country.items()
        if re.match(r"^[A-Z]{2}$", c) and
        not any(kw in info["name"] for kw in [
            "income", "World", " Africa", " Europe", " Asia", "America",
            "Pacific", "Caribbean", "HIPC", "IDA", "IBRD", "Sub-Saharan",
            "dividend", "states", "Middle East",
        ])
    }

    good = {}
    for c, info in genuine.items():
        yr1, v1 = get_near_year(info["vals"], 1993, 4)
        yr2, v2 = get_near_year(info["vals"], 2020, 3)
        if v1 is not None and v2 is not None:
            good[c] = {"name": info["name"], "a": v1, "b": v2, "ya": yr1, "yb": yr2}

    print(f"Countries: {len(good)}")
    for c, v in sorted(good.items(), key=lambda x: -x[1]["a"])[:20]:
        print(f"  {v['name']}: {v['a']:.1f}% ({v['ya']}) -> {v['b']:.1f}% ({v['yb']})")
    return by_country, c, genuine, get_near_year, good, v, v1, v2, yr1, yr2


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — directly shows before/after with visual direction
        - **Metric**: Poverty gap (mean shortfall from $3/day) — measures depth not just headcount
        - **Color**: Diverging green/amber by magnitude of reduction
        - **Highlight**: China went from 34.4% to 0%; Burundi barely moved (41% to 32%)
        - **Anomalies**: Kenya and Colombia slightly increased — structural poverty persistence
        """
    )
    return


@app.cell
def _(json, good):
    chart_data = [
        {"n": v["name"], "a": v["a"], "b": v["b"], "ya": v["ya"], "yb": v["yb"]}
        for c, v in sorted(good.items(), key=lambda x: -x[1]["a"])
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
