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
        # Industry Value Added (% of GDP) -- Methodology

        Documents the data pipeline for viz-511: a trend-lines chart showing
        how industry's share of GDP has shifted across major economies since 1994.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-IND-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    selected = {'China', 'Korea, Rep.', 'Bangladesh', 'Indonesia', 'France',
                'Brazil', 'India', 'Germany', 'Japan'}
    year_start, year_end = 1994, 2023
    country_data = {}
    for p in data:
        c = p['countryName']
        if c in selected and p['value'] is not None and year_start <= p['year'] <= year_end:
            if c not in country_data:
                country_data[c] = {}
            country_data[c][p['year']] = round(p['value'], 2)
    print(f"Countries with data: {list(country_data.keys())}")
    return country_data, selected, year_end, year_start


@app.cell
def _(country_data, year_end, year_start):
    chart_data = []
    for c, ydata in country_data.items():
        series = [ydata.get(y) for y in range(year_start, year_end + 1)]
        non_null = sum(1 for v in series if v is not None)
        if non_null >= 20:
            chart_data.append({'n': c, 's': series, 'y0': year_start, 'step': 1})
    chart_data.sort(key=lambda x: -(x['s'][-1] or 0))
    print(f"Series in chart: {len(chart_data)}")
    for item in chart_data:
        v_start = item['s'][0]
        v_end = item['s'][-1]
        print(f"  {item['n']}: {v_start} -> {v_end}")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows trajectories over 30 years for 9 economies
        - **Country selection**: Mix of industrializing (Bangladesh), stable-high (Indonesia, Korea,
          China), and deindustrializing (Germany, Japan, France, Brazil, India)
        - **Time range**: 1994–2023 (all countries have data from 1994)
        - **Color**: By trajectory group — rising, stable, declining, sharply declining
        - **Highlights**: Bangladesh's dramatic rise vs. Brazil's sharp deindustrialization
        """
    )
    return


@app.cell
def _(chart_data, json):
    print(json.dumps(chart_data, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
