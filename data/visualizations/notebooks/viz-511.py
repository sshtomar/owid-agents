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
        # Maternal Lifetime Risk — Methodology

        Documents the data pipeline behind viz-511: slope chart of maternal lifetime risk
        comparing 2000 and 2023 for the 20 highest-risk countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_keywords = ['World', 'Africa', 'Asia', 'Europe', 'OECD', 'income', 'dividend', 'Arab', 'Euro',
                    'Caribbean', 'Pacific', 'Latin', 'Sub-Saharan', 'East Asia', 'Middle East',
                    'North America', 'Fragile', 'IDA', 'IBRD', 'Heavily', 'Least', 'Small',
                    'states', 'development', 'South Asia', 'FCV', 'Conflict']
    real = [x for x in data if not any(kw.lower() in x['countryName'].lower() for kw in agg_keywords) and x['value'] is not None]
    print(f"Country-level points: {len(real)}")
    return (agg_keywords, real)


@app.cell
def _(real):
    v2000 = {x['countryName']: x['value'] for x in real if x['year'] == 2000}
    v2023 = {x['countryName']: x['value'] for x in real if x['year'] == 2023}
    common = set(v2000) & set(v2023)
    print(f"Countries with both 2000 and 2023 data: {len(common)}")
    return common, v2000, v2023


@app.cell
def _(common, v2000, v2023):
    # Convert "1 in X" to "deaths per 10,000" for display: 10000/X
    # Higher = worse (more deaths per 10,000 women)
    slope = []
    for c in common:
        a = round(10000 / v2000[c], 1)
        b = round(10000 / v2023[c], 1)
        slope.append({'n': c, 'a': a, 'b': b})
    slope.sort(key=lambda x: x['a'], reverse=True)
    # Keep top 20 high-risk countries (2000 value >= ~192 per 10,000)
    selected = slope[:20]
    print(f"Selected {len(selected)} countries")
    print(f"Range in 2000: {selected[-1]['a']} to {selected[0]['a']} per 10,000")
    for s in selected[:5]:
        print(f"  {s['n']}: {s['a']} -> {s['b']}")
    return selected, slope


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart with log y-scale (values span 26–1000 per 10,000)
        - **Country selection**: Top 20 by 2000 risk — all Sub-Saharan African + Afghanistan + Bangladesh
        - **Metric**: Deaths per 10,000 women over lifetime (inverted from "1 in X")
        - **Color**: Improvement ratio (2000 value / 2023 value); green = large improvement
        - **Key stories**: Bangladesh improved 7x; Chad improved only 2x; Ethiopia 7x
        """
    )
    return


@app.cell
def _(json, selected):
    chart_data = selected
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
