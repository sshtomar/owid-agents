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
        # Men's Survival to Age 65 — Methodology

        Documents the data pipeline for viz-512 (slope chart: 1960 vs 2020).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-TO65-MA-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    aggregate_kw = ['Africa', 'Arab World', 'Caribbean', 'Europe', 'Euro area', 'European Union',
                    'income', 'demographic', 'America', 'Pacific', 'South Asia', 'OECD', 'World',
                    'Heavily', 'IBRD', 'IDA', 'Fragility', 'states', 'Middle East', 'Least developed']
    by_code = {}
    for row in data:
        by_code.setdefault(row['country'], []).append(row)

    slope_data = []
    for code, pts_list in sorted(by_code.items(), key=lambda x: x[1][0]['countryName']):
        name = pts_list[0]['countryName']
        if any(kw in name for kw in aggregate_kw):
            continue
        pts = sorted(pts_list, key=lambda x: x['year'])
        v1960 = next((p['value'] for p in pts if p['year'] == 1960), None)
        v2020 = next((p['value'] for p in pts if p['year'] == 2020), None)
        if v1960 is not None and v2020 is not None:
            slope_data.append({'n': name, 'a': round(v1960, 1), 'b': round(v2020, 1)})

    slope_data.sort(key=lambda x: x['b'], reverse=True)
    print(f"Countries with 1960+2020 data: {len(slope_data)}")
    return aggregate_kw, by_code, slope_data


@app.cell
def _(slope_data):
    values_2020 = [d['b'] for d in slope_data]
    print(f"2020 range: {min(values_2020):.1f}% - {max(values_2020):.1f}%")
    # Biggest absolute change
    for d in sorted(slope_data, key=lambda x: x['b'] - x['a'], reverse=True)[:5]:
        print(f"  {d['n']}: {d['a']} -> {d['b']} (+{d['b']-d['a']:.1f} pp)")
    return values_2020,


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — directly shows before/after at two key time points
        - **Year points**: 1960 and 2020 (60 years apart)
        - **Country selection**: All 50 countries with data at both endpoints; sorted by 2020 value
        - **Color**: By 2020 value (outcome, not change); shows how far each country has come
        - **Highlights**: China rose from 16% to 82% — most dramatic single-country gain visible
        """
    )
    return


@app.cell
def _(json, slope_data):
    import json as _json
    # Top 50 by 2020 value
    chart_data = slope_data[:50]
    print(_json.dumps(chart_data, separators=(',', ':')))
    return chart_data,


if __name__ == "__main__":
    app.run()
