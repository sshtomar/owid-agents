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
        # Rise of the Mega-City — Methodology

        Documents the data pipeline for viz-514 (trend lines: population in cities >1M).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-URB-MCTY-TL-ZS.json"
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

    # Selected codes: diverse countries + regional aggregates
    selected = ['JP', 'KR', 'BR', 'AU', 'CN', 'IN', 'AO', 'ID', 'ZJ', 'ZG', '8S', '1W']
    present = {c: sorted(by_code[c], key=lambda x: x['year']) for c in selected if c in by_code}
    print(f"Found {len(present)} of {len(selected)} selected entities")
    for code, pts in present.items():
        print(f"  {code}: {pts[0]['countryName']}: {pts[0]['value']:.1f}% (1960) -> {pts[-1]['value']:.1f}% ({pts[-1]['year']})")
    return by_code, present, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows 60-year trajectory of urbanization toward mega-cities
        - **Selection**: Mix of fast-growing (China, Angola), already-high (Japan, Australia), and regional aggregates
        - **Time range**: 1960-2020 in 5-year steps
        - **Highlights**: Japan at 65% — 2 in 3 Japanese live in a city over 1 million; China quadrupled its share
        """
    )
    return


@app.cell
def _(json, present):
    import json as _json
    chart_data = []
    for code, pts in present.items():
        name = pts[0]['countryName'].replace('Korea, Rep.', 'South Korea')
        name = name.replace('Latin America & Caribbean', 'Latin America')
        series = []
        for y in range(1960, 2025, 5):
            match = next((p['value'] for p in pts if p['year'] == y), None)
            series.append(round(match, 1) if match is not None else None)
        chart_data.append({'n': name, 's': series, 'y0': 1960, 'step': 5})
    print(_json.dumps(chart_data, separators=(',', ':')))
    return chart_data,


if __name__ == "__main__":
    app.run()
