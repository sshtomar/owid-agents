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
        # Total GHG Emissions Trend Lines — Methodology

        Multi-line trend chart showing total greenhouse gas emissions (excluding LULUCF)
        for 8 major economies from 1990 to 2024. Highlights China's quadrupling,
        India's tripling, and the decline in Japan, Germany, and others.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-GHG-ALL-MT-CE-AR5.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    TARGET = ['China', 'India', 'Japan', 'Germany', 'Canada', 'Brazil', 'Indonesia', 'Iran, Islamic Rep.']
    real = {
        c: sorted([x for x in data if x['countryName'] == c and x['value'] is not None], key=lambda x: x['year'])
        for c in TARGET
    }
    for c in TARGET:
        rows = real[c]
        if rows:
            print(f"{c}: {rows[0]['year']}-{rows[-1]['year']}, latest={rows[-1]['value']:.0f} Mt CO2e")
    return TARGET, real


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — continuous time series 1990–2024
        - **Country selection**: 8 largest emitters with full data (US/Russia not in this dataset)
        - **Sampling**: Annual for China/India (fast-moving), 5-year for others (space)
        - **Color**: Warm for large/rising emitters (China=red, India=orange), cool for declining
        - **Story**: China's trajectory now exceeds all 6 other countries combined
        """
    )
    return


@app.cell
def _(json, real):
    sample_years_sparse = {1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024}
    chart_data = []
    for name, rows in real.items():
        display_name = name.replace('Iran, Islamic Rep.', 'Iran')
        if name in ('China', 'India'):
            pts = [{'y': r['year'], 'v': round(r['value'])} for r in rows if r['year'] >= 1990]
        else:
            pts = [{'y': r['year'], 'v': round(r['value'])} for r in rows if r['year'] in sample_years_sparse]
        chart_data.append({'n': display_name, 's': pts})
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
