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
        # Urban Electricity Access in Developing Countries — Methodology

        Documents the data pipeline for viz-515 (trend lines: 2000-2024).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-ELC-ACCS-UR-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    by_code = {}
    for row in data:
        by_code.setdefault(row['country'], []).append(row)

    # Focus on developing countries with interesting variation
    selected = ['TD', 'CD', 'AO', 'BF', 'KE', 'ET', 'AF', 'BD', 'KH', 'GH', 'CM', 'IN', 'CN']
    present = {c: sorted(by_code[c], key=lambda x: x['year']) for c in selected if c in by_code}
    print(f"Found {len(present)} of {len(selected)} countries")
    for code, pts in present.items():
        v2000 = next((p['value'] for p in pts if p['year'] == 2000), None)
        v2024 = next((p['value'] for p in pts if p['year'] == 2024), None)
        print(f"  {code}: {pts[0]['countryName']}: 2000={v2000:.1f}% -> 2024={v2024:.1f}%")
    return by_code, present, selected


@app.cell
def _(present):
    # Countries that reached 100%
    for code, pts in present.items():
        v2024 = next((p['value'] for p in pts if p['year'] == 2024), None)
        if v2024 and v2024 >= 99:
            yr100 = next((p['year'] for p in pts if p['value'] >= 99.5), None)
            print(f"{pts[0]['countryName']} reached ~100% by {yr100}")
    return


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows annual progress from 2000-2024
        - **Selection**: Developing countries spanning full range from 10% (Chad, 2000) to 100% (China, India)
        - **Time range**: 2000-2024 annual; 1990 data missing for most countries
        - **Color**: By 2024 outcome (how far they've come)
        - **Highlights**: Even cities weren't universally electrified in 2000; most rapid gains in Kenya, Cambodia
        """
    )
    return


@app.cell
def _(json, present):
    import json as _json
    chart_data = []
    for code, pts in present.items():
        name = pts[0]['countryName'].replace('Congo, Dem. Rep.', 'DR Congo')
        series = [next((p['value'] for p in pts if p['year'] == y), None) for y in range(2000, 2025)]
        series = [round(v, 1) if v is not None else None for v in series]
        chart_data.append({'n': name, 's': series, 'y0': 2000, 'step': 1})
    print(_json.dumps(chart_data, separators=(',', ':')))
    return chart_data,


if __name__ == "__main__":
    app.run()
