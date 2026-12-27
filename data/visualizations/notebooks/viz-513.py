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
        # Population in Low-Elevation Coastal Zones — Methodology

        Documents the data pipeline behind viz-513: bar chart showing
        the share of national population in areas below 5m elevation.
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
    skip_keywords = ['World', ' income', ' countries', 'region', 'area', 'dividend', 'union',
                     'classification', 'developing', 'OECD', 'fragile', 'blend', 'IDA', 'IBRD',
                     'Europe &', '& Pacific', 'America', 'Africa', 'Asia', 'Middle East',
                     'South Asia', 'Sub-Saharan', 'Central ', 'Latin ', 'North America',
                     'Caribbean', 'Euro', 'Baltics', 'Least developed', 'Other small',
                     'Small states', 'Pacific island', 'FCV', 'Conflict', 'Fragil',
                     'Greenland', 'Gibraltar', 'Cayman', 'British Virgin', 'French Polynesia',
                     'Curacao', 'Aruba', 'Faroe']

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
        latest_year = max(v.keys())
        b = v[latest_year]
        result.append({'n': c, 'v': round(b, 1), 'yr': latest_year})

    result.sort(key=lambda x: x['v'], reverse=True)
    print(f"Countries: {len(result)}")
    for r in result[:25]:
        print(f"  {r['n']}: {r['v']}% ({r['yr']})")
    return countries_data, result, skip_keywords


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — allows easy comparison across many countries
        - **Country selection**: Top 25 countries by share of population in low-elevation coastal zones
        - **Excluded**: Dependent territories and small islands without representative governance
        - **Data year**: 2015 (most recent available)
        - **Color encoding**: Sequential warm palette from yellow (lowest risk) to dark red (highest)
        - **Key insight**: Guyana (78.5%) is the world's most vulnerable country — most of its
          population lives on a coastal plain below sea level protected only by Dutch-era sea walls.
          Japan (12.4%) has 15M+ people at risk in absolute terms.
        """
    )
    return


@app.cell
def _(json, result):
    name_map = {
        'Egypt, Arab Rep.': 'Egypt',
        'Bahamas, The': 'Bahamas',
        'Hong Kong SAR, China': 'Hong Kong',
        'Brunei Darussalam': 'Brunei',
        'Antigua and Barbuda': 'Antigua & Barbuda',
    }

    top25 = result[:25]
    chart_data = [{'n': name_map.get(r['n'], r['n']), 'v': r['v']} for r in top25]
    print(json.dumps(chart_data, separators=(',', ':')))
    return chart_data, name_map, top25


if __name__ == "__main__":
    app.run()
