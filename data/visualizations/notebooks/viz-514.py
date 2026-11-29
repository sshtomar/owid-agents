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
        # Gross Capital Formation (% of GDP) -- Methodology

        Documents the data pipeline for viz-514: trend lines showing
        investment rates across major economies 1990-2023.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NE-GDI-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    selected = {'China', 'Korea, Rep.', 'Germany', 'Japan', 'India',
                'Brazil', 'France', 'Indonesia', 'Bangladesh', 'Ghana'}
    year_start, year_end = 1990, 2023
    country_data = {}
    for p in data:
        c = p['countryName']
        if c in selected and p['value'] is not None and year_start <= p['year'] <= year_end:
            if c not in country_data:
                country_data[c] = {}
            country_data[c][p['year']] = round(p['value'], 2)
    return country_data, selected, year_end, year_start


@app.cell
def _(country_data, year_end, year_start):
    chart_data = []
    for c, ydata in country_data.items():
        series = [ydata.get(y) for y in range(year_start, year_end + 1)]
        non_null = sum(1 for v in series if v is not None)
        if non_null >= 25:
            chart_data.append({'n': c, 's': series, 'y0': year_start, 'step': 1})
    chart_data.sort(key=lambda x: -(x['s'][-1] or 0))
    for item in chart_data:
        print(f"  {item['n']}: {item['s'][0]} -> {item['s'][-1]}")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows investment rate trajectories 1990-2023
        - **Country selection**: Major economies with divergent patterns
        - **Highlights**: China's sustained 40%+ investment; Japan's decline from 37%; Bangladesh's rise
        - **Note**: Ireland has a data artefact in 2019 (IP transfer spike) so excluded
        """
    )
    return


@app.cell
def _(chart_data, json):
    print(json.dumps(chart_data, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
