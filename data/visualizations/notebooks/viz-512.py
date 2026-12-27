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
        # Energy Imports, Net (% of Energy Use) — Methodology

        Documents the data pipeline behind viz-512: horizontal bar chart
        showing net energy import dependence for major economies.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-IMP-CONS-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    skip_keywords = ['World', ' income', ' countries', 'region', 'area', 'dividend', 'union',
                     'classification', 'developing', 'OECD', 'fragile', 'blend', 'IDA', 'IBRD',
                     'Europe &', '& Pacific', 'America', 'Africa', 'Asia', 'Middle East',
                     'South Asia', 'Sub-Saharan', 'Central ', 'Latin ', 'North America',
                     'Caribbean', 'Euro', 'Baltics', 'Least developed', 'Other small',
                     'Small states', 'Pacific island', 'FCV', 'Conflict', 'Fragil',
                     'Curacao', 'Aruba', 'Equatorial Guinea', 'Bahrain', 'Gibraltar']

    countries_data = {}
    for x in data:
        name = x['countryName']
        skip = any(kw.lower() in name.lower() for kw in skip_keywords)
        if not skip and x['value'] is not None:
            if name not in countries_data:
                countries_data[name] = {}
            countries_data[name][x['year']] = x['value']

    result = []
    for c, v in countries_data.items():
        latest_year = max((y for y in v if y >= 2018), default=None)
        if latest_year is None:
            continue
        b = v[latest_year]
        result.append({'n': c, 'v': round(b, 1), 'yr': latest_year})

    result.sort(key=lambda x: x['v'], reverse=True)
    print(f"Countries: {len(result)}")
    for r in result:
        print(f"  {r['n']}: {r['v']}% ({r['yr']})")
    return countries_data, result, skip_keywords


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — best for comparing signed values across many countries
        - **Country selection**: 33 major economies representing the spectrum of energy dependence
        - **Color encoding**: Warm (orange) for net importers; cool (green) for net exporters
        - **Values capped** at ±250% to prevent extreme oil-state values from distorting the chart
        - **Key insight**: Japan (87%), Germany (70%), Italy (79%) are heavily dependent on energy imports;
          Canada (-95%), Australia (-211%), Iraq (-223%) are massive net exporters
        """
    )
    return


@app.cell
def _(json, result):
    # Selected economies for the chart
    selected = {
        'Japan', 'Korea, Rep.', 'Italy', 'Germany', 'Georgia', 'Armenia',
        'Greece', 'Belgium', 'Ireland', 'Belarus', 'Jordan', 'Chile',
        'Croatia', 'Austria', 'Denmark', 'France', 'India', 'China',
        'Estonia', 'Israel', 'Brazil', 'Argentina', 'Bolivia', 'Iran, Islamic Rep.',
        'Ecuador', 'Indonesia', 'Canada', 'Kazakhstan', 'Algeria', 'Colombia',
        'Iraq', 'Australia', 'Azerbaijan'
    }

    name_map = {'Korea, Rep.': 'South Korea', 'Iran, Islamic Rep.': 'Iran'}

    chart_data = []
    for r in result:
        if r['n'] in selected:
            chart_data.append({'n': name_map.get(r['n'], r['n']), 'v': r['v']})

    chart_data.sort(key=lambda x: x['v'], reverse=True)
    print(json.dumps(chart_data, separators=(',', ':')))
    return chart_data, name_map, selected


if __name__ == "__main__":
    app.run()
