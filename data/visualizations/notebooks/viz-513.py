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
        # Lifetime Risk of Maternal Death -- Methodology

        Trend lines showing how the lifetime risk of dying from maternal causes
        has evolved 1985-2023, using a log scale to show the full range from
        sub-Saharan Africa (~4-8%) to Japan and Finland (~0.003-0.01%).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK-ZS.json"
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
                          'Euro', 'Baltics', 'Central', 'Other', 'small states', 'states',
                          'FCV', 'Fragility', 'situations']
    countries_data = {}
    for p in data:
        name = p['countryName']
        if p['value'] is not None and not any(kw.lower() in name.lower() for kw in aggregate_keywords):
            if name not in countries_data:
                countries_data[name] = []
            countries_data[name].append({'y': p['year'], 'v': round(p['value'], 4)})
    print(f"Individual countries: {len(countries_data)}")
    return (countries_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines on log scale -- the 1000x difference between
          Chad (~8%) and Japan (~0.003%) requires log scale to show all trajectories
        - **Country selection**: 11 countries spanning the full risk spectrum,
          with notable decliners across all income levels
        - **Highlights**: Afghanistan declined from 14% in 1985 to 2.5% in 2023;
          India fell from 3% to 0.16%; Japan's risk is 1500x lower than Chad's
        """
    )
    return


@app.cell
def _(json, countries_data):
    selected = ['Chad', 'Afghanistan', 'Congo, Dem. Rep.', 'Guinea', 'Burundi',
                'India', 'Bangladesh', 'Cambodia', 'Brazil', 'Finland', 'Japan']
    chart_data = []
    for name in selected:
        if name in countries_data:
            pts = sorted(countries_data[name], key=lambda x: x['y'])
            chart_data.append({'n': name, 'pts': pts})
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
