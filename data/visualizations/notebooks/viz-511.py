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
        # Women's Survival to Age 65 — Methodology

        Documents the data pipeline and editorial decisions for viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-TO65-FE-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Filter to real countries (non-aggregate) and selected set
    selected_codes = ['JP', 'KR', 'FR', 'AU', 'DE', 'BR', 'CN', 'ID', 'EG', 'IN', 'BD', 'ET', 'GH', 'AO', 'AF']
    by_code = {}
    for row in data:
        by_code.setdefault(row['country'], []).append(row)
    filtered = {c: sorted(by_code[c], key=lambda x: x['year']) for c in selected_codes if c in by_code}
    print(f"Countries selected: {len(filtered)}")
    for code, pts in filtered.items():
        print(f"  {code}: {pts[0]['countryName']}: {pts[0]['year']}-{pts[-1]['year']}")
    return by_code, filtered, selected_codes


@app.cell
def _(filtered):
    # Summary statistics
    all_values = [p['value'] for pts in filtered.values() for p in pts]
    print(f"Value range: {min(all_values):.1f}% - {max(all_values):.1f}%")
    # Biggest improvers
    changes = {}
    for code, pts in filtered.items():
        v1960 = next((p['value'] for p in pts if p['year'] == 1960), None)
        v2020 = next((p['value'] for p in pts if p['year'] == 2020), None)
        if v1960 and v2020:
            changes[pts[0]['countryName']] = v2020 - v1960
    for name, ch in sorted(changes.items(), key=lambda x: -x[1]):
        print(f"  {name}: +{ch:.1f} pp")
    return all_values, changes


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows 60-year trajectory, not just endpoints
        - **Country selection**: 15 countries spanning full income range; all in A-K alphabetical range of WB dataset
        - **Time range**: 1960-2020 in 5-year steps (last point 2020)
        - **Color**: By improvement magnitude (absolute pp gain 1960-2020); warm = modest gain, cool/green = large gain
        - **Highlights**: China +66.9pp is the standout; developed countries started high and improved steadily
        """
    )
    return


@app.cell
def _(json, filtered):
    # Final data export — 5-year intervals, shape: {n, s, y0, step}
    import json as _json
    chart_data = []
    for code, pts in filtered.items():
        name = pts[0]['countryName'].replace('Korea, Rep.', 'South Korea').replace('Egypt, Arab Rep.', 'Egypt')
        series = []
        for y in range(1960, 2025, 5):
            match = next((p['value'] for p in pts if p['year'] == y), None)
            series.append(round(match, 1) if match is not None else None)
        chart_data.append({'n': name, 's': series, 'y0': 1960, 'step': 5})
    print(_json.dumps(chart_data, separators=(',', ':')))
    return chart_data,


if __name__ == "__main__":
    app.run()
