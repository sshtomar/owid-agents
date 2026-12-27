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
        # Services Value Added (% of GDP) — Methodology

        Documents the data pipeline behind viz-511: slope chart showing
        how GDP composition shifted towards services, 2000–2024.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-SRV-TOTL-ZS.json"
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
                     'Small states', 'Pacific island', 'FCV', 'Conflict', 'Fragil']

    countries_data = {}
    for x in data:
        name = x['countryName']
        skip = any(kw.lower() in name.lower() for kw in skip_keywords)
        if not skip and x['value'] is not None:
            if name not in countries_data:
                countries_data[name] = {}
            countries_data[name][x['year']] = x['value']

    # Build slope: 2000 -> latest
    result = []
    for c, v in countries_data.items():
        if 2000 not in v:
            continue
        latest_year = max((y for y in v if y >= 2020), default=None)
        if latest_year is None:
            continue
        a = v[2000]
        b = v[latest_year]
        result.append({'n': c, 'a': round(a, 1), 'b': round(b, 1)})

    result.sort(key=lambda x: x['b'], reverse=True)
    print(f"Countries with 2000 and 2020+ data: {len(result)}")
    return countries_data, result, skip_keywords


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — ideal for showing change between two time points across many entities
        - **Country selection**: 20 countries representing diverse economic trajectories:
          high-services (Hong Kong, Japan, France), rising services (China, Botswana, Georgia),
          declining services (Guyana, Chad — new oil economies)
        - **Time range**: 2000 to 2024 (or latest available)
        - **Color encoding**: Diverging palette by change magnitude (pp = percentage points)
        - **Key insight**: Most economies are becoming more service-oriented;
          new petrostates diverge sharply downward
        """
    )
    return


@app.cell
def _(json, result):
    # Selected 20 countries for the chart
    selected = {
        'Hong Kong SAR, China': 'Hong Kong',
        'Belgium': 'Belgium',
        'France': 'France',
        'Japan': 'Japan',
        'Germany': 'Germany',
        'Australia': 'Australia',
        'Canada': 'Canada',
        'Denmark': 'Denmark',
        'Bulgaria': 'Bulgaria',
        'Botswana': 'Botswana',
        'Georgia': 'Georgia',
        'Korea, Rep.': 'South Korea',
        'China': 'China',
        'India': 'India',
        'Indonesia': 'Indonesia',
        'Ghana': 'Ghana',
        'Iraq': 'Iraq',
        'Argentina': 'Argentina',
        'Chad': 'Chad',
        'Guyana': 'Guyana',
    }

    chart_data = []
    for r in result:
        if r['n'] in selected:
            chart_data.append({'n': selected[r['n']], 'a': r['a'], 'b': r['b']})

    chart_data.sort(key=lambda x: x['b'], reverse=True)
    print(json.dumps(chart_data, separators=(',', ':')))
    return chart_data, selected


if __name__ == "__main__":
    app.run()
