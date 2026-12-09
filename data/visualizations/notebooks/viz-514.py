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
        # Population Below 5m Elevation -- Methodology

        Horizontal bar chart showing the share of each country's population
        living in low-elevation coastal zones (below 5m above sea level), 2015.
        These populations face the highest long-run risk from sea-level rise.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-POP-EL5M-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    print(f"Years: {sorted(set(p['year'] for p in data if p['value'] is not None))}")
    return data, meta, raw


@app.cell
def _(data):
    aggregate_keywords = ['World', 'income', 'dividend', 'region', 'area', 'countries',
                          'Europe', 'Asia', 'Africa', 'Latin', 'Middle', 'America',
                          'Pacific', 'South', 'Caribbean', 'OECD', 'IBRD', 'IDA',
                          'Euro', 'Baltics', 'Central', 'Other', 'small states', 'states',
                          'FCV', 'Fragility', 'situations']
    skip = {'Gibraltar', 'Greenland', 'Cayman Islands', 'British Virgin Islands',
            'French Polynesia', 'Faroe Islands', 'New Caledonia', 'Isle of Man',
            'Channel Islands', 'Puerto Rico', 'Guam', 'Virgin Islands (U.S.)',
            'Macao SAR, China', 'Hong Kong SAR, China', 'West Bank and Gaza', 'Bermuda'}
    c2015 = {}
    for p in data:
        if p['year'] == 2015 and p['value'] is not None:
            name = p['countryName']
            if not any(kw.lower() in name.lower() for kw in aggregate_keywords) and name not in skip:
                c2015[name] = round(p['value'], 1)
    top20 = sorted(c2015.items(), key=lambda x: -x[1])[:20]
    print(f"Top 20 countries by % pop below 5m (2015):")
    for name, v in top20:
        print(f"  {v:.1f}%  {name}")
    return (top20, c2015)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart -- comparing a single value across many
          countries is a classic use for ranked horizontal bars
        - **Year**: 2015 (most recent available; indicator is geography-based so changes slowly)
        - **Country selection**: Top 20 sovereign nations by share of population below 5m;
          excludes non-sovereign territories
        - **Color**: By magnitude -- same improvement-band palette to signal risk level
        - **Highlights**: Guyana leads at 78.5% (coastal agriculture); Pacific island states
          Kiribati and Fiji face existential risk; Egypt 16%, Japan 12%, Indonesia 8.8%
          represent large populations in absolute terms
        """
    )
    return


@app.cell
def _(json, top20):
    name_map = {
        "Egypt, Arab Rep.": "Egypt",
        "Bahamas, The": "Bahamas",
        "Brunei Darussalam": "Brunei",
        "Antigua and Barbuda": "Antigua & Barbuda",
    }
    chart_data = [{'n': name_map.get(n, n), 'v': v} for n, v in top20]
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
