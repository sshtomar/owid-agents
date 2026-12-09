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
        # Primary School Grade Repetition Rate -- Methodology

        This notebook documents the data pipeline behind the visualization showing
        grade repetition rates across countries from 1970 to 2019.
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
def _(data):
    aggregate_keywords = ['World', 'income', 'dividend', 'region', 'area', 'countries',
                          'Europe', 'Asia', 'Africa', 'Latin', 'Middle', 'America',
                          'Pacific', 'South', 'Caribbean', 'OECD', 'IBRD', 'IDA',
                          'Euro', 'Baltics', 'Central', 'Other', 'small states', 'states']
    countries_data = {}
    for p in data:
        name = p['countryName']
        if p['value'] is not None and not any(kw.lower() in name.lower() for kw in aggregate_keywords):
            if name not in countries_data:
                countries_data[name] = []
            countries_data[name].append({'y': p['year'], 'v': round(p['value'], 2)})
    print(f"Individual countries: {len(countries_data)}")
    return (countries_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines -- shows how grade repetition evolved over time
        - **Country selection**: 12 countries spanning the full range from near-0% (Korea, Finland)
          to persistently high rates (Congo, Burundi, Chad). Includes notable decliners (India, Brazil).
        - **Time range**: 1970-2019 (full data range)
        - **Color**: Improvement-band coloring by final-year value
        - **Highlights**: Sub-Saharan Africa countries have 20-35% rates; East Asian and
          Nordic countries effectively eliminated repetition decades ago; India/Brazil show
          dramatic declines.
        """
    )
    return


@app.cell
def _(json, countries_data):
    selected = ['Congo, Rep.', 'Burundi', 'Chad', 'Brazil', 'Guatemala',
                'Dominican Republic', 'India', 'Bangladesh', 'Egypt, Arab Rep.',
                'France', 'Finland', 'Korea, Rep.']
    chart_data = []
    for name in selected:
        if name in countries_data:
            pts = sorted(countries_data[name], key=lambda x: x['y'])
            chart_data.append({'n': name, 'pts': pts})
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
