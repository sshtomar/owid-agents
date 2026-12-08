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
        # Coal Rents (% of GDP) — Methodology

        This notebook documents the data pipeline behind viz-512.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NY-GDP-COAL-RT-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    from collections import defaultdict
    target = ['China', 'India', 'Indonesia', 'Australia', 'Kazakhstan', 'Colombia',
               'Bosnia and Herzegovina', 'Botswana']
    country_data = defaultdict(list)
    for p in data:
        if p['countryName'] in target and p['value'] is not None and p['year'] >= 1990:
            country_data[p['countryName']].append({'y': p['year'], 'v': round(p['value'], 3)})
    result = []
    for name in target:
        if name in country_data:
            pts = sorted(country_data[name], key=lambda x: x['y'])
            result.append({'n': name, 'pts': pts})
    print(f"Series prepared for {len(result)} countries")
    return country_data, result, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — time series for multiple entities with hover isolation
        - **Country selection**: The 8 economies with the highest average coal rents in recent years (2010–2021), excluding Cabo Verde (data appears anomalous for a small island economy)
        - **Time range**: 1990–2021
        - **Highlights**: All major coal economies show a sharp synchronised spike in 2008 driven by the global commodity price boom; China peaked at 4.95% in 2008; most countries now well below 1%
        """
    )
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
