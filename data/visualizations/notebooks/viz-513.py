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
        # Lifetime Risk of Maternal Death — Methodology

        Documents the data pipeline for viz-513 (horizontal bar chart).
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
    aggregate_kw = ['Africa', 'Arab World', 'Caribbean', 'Europe', 'Euro area', 'European Union',
                    'income', 'demographic', 'America', 'Pacific', 'South Asia', 'OECD', 'World',
                    'Heavily', 'IBRD', 'IDA', 'Fragility', 'states', 'Middle East', 'Least developed']
    by_code = {}
    for row in data:
        by_code.setdefault(row['country'], []).append(row)

    bar_data = []
    for code, pts_list in sorted(by_code.items(), key=lambda x: x[1][0]['countryName']):
        name = pts_list[0]['countryName']
        if any(kw in name for kw in aggregate_kw):
            continue
        pts = sorted(pts_list, key=lambda x: x['year'])
        v2023 = next((p['value'] for p in pts if p['year'] == 2023), None)
        v2000 = next((p['value'] for p in pts if p['year'] == 2000), None)
        if v2023 is None:
            continue
        bar_data.append({'n': name, 'v': round(v2023, 3), 'v2000': round(v2000, 3) if v2000 else None})

    bar_data.sort(key=lambda x: x['v'], reverse=True)
    print(f"Countries with 2023 data: {len(bar_data)}")
    return aggregate_kw, bar_data, by_code


@app.cell
def _(bar_data):
    print("Top 10 highest risk (2023):")
    for d in bar_data[:10]:
        ratio = f"1 in {round(100/d['v'])}" if d['v'] > 0 else "N/A"
        print(f"  {d['n']}: {d['v']:.3f}%  ({ratio})")
    print("\nLowest risk countries (all near 0):")
    for d in bar_data[-5:]:
        print(f"  {d['n']}: {d['v']:.4f}%")
    return


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar — directly comparable magnitudes across countries
        - **Year**: 2023 (most recent); dashed marker shows 2000 for context
        - **Selection**: Top 25 countries by risk (the story is in the extreme high end)
        - **Color**: By value (risk level); red = highest risk, green = lower risk
        - **Highlights**: Chad at 4.2% means 1 in 24 women dies from maternal causes
        """
    )
    return


@app.cell
def _(json, bar_data):
    import json as _json
    chart_data = bar_data[:25]
    for d in chart_data:
        d['n'] = d['n'].replace('Korea, Rep.', 'South Korea').replace('Egypt, Arab Rep.', 'Egypt')
        d['n'] = d['n'].replace(', The', '').replace('Congo, Dem. Rep.', 'DR Congo')
    print(_json.dumps(chart_data, separators=(',', ':')))
    return chart_data,


if __name__ == "__main__":
    app.run()
