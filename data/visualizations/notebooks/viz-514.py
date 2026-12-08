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
        # Population in Low Elevation Coastal Zones — Methodology

        This notebook documents the data pipeline behind viz-514.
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
    return data, meta, raw


@app.cell
def _(data):
    from collections import defaultdict
    aggregate_keywords = ['World', 'Africa', 'Asia', 'Europe', 'America', 'Arab', 'OECD',
                           'IBRD', 'IDA', 'income', 'dividend', 'states', 'Euro area',
                           'fragil', 'Central ', 'East ', 'South ', 'West ', 'North ',
                           'Pacific', 'Caribbean', 'Middle', 'Latin', 'Sub-Saharan',
                           'developing', 'Heavily', 'blend', 'Conflict']
    territory_names = ['Gibraltar', 'Greenland', 'Cayman Islands', 'French Polynesia',
                        'British Virgin Islands', 'Bermuda', 'Isle of Man', 'Hong Kong SAR, China',
                        'Macao SAR, China', 'Faroe Islands', 'New Caledonia', 'Puerto Rico',
                        'Channel Islands', 'Sint Maarten', 'St. Martin', 'Turks and Caicos']
    def is_country(name):
        if name in territory_names:
            return False
        return not any(kw.lower() in name.lower() for kw in aggregate_keywords)

    pts = [p for p in data if p['value'] is not None and is_country(p['countryName'])]
    country_years = defaultdict(dict)
    for p in pts:
        country_years[p['countryName']][p['year']] = p['value']

    latest = []
    for country, ydata in country_years.items():
        yr = max(ydata.keys())
        latest.append({'n': country, 'v': round(ydata[yr], 2)})
    latest.sort(key=lambda x: -x['v'])
    selected = [c for c in latest if c['v'] >= 2.0][:25]
    print(f"Selected {len(selected)} countries")
    return country_years, is_country, latest, pts, selected, territory_names


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — comparing single values across many entities
        - **Country selection**: Top 25 sovereign countries (excluding territories/dependencies) by share of population below 5m elevation (2015 data)
        - **Highlights**: Guyana has 78% of its population in low coastal areas — primarily in the coastal strip where the capital Georgetown is located; Japan has 12.4% (around 15 million people); Bangladesh has 8.4% (around 14 million people)
        - **Note**: Data year is 2015 (last available); the indicator uses a geographic elevation threshold, not modelled flood risk
        """
    )
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
