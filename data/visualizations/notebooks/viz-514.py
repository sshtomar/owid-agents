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
        # Industry Value Added (% of GDP) Trends, 1990–2022

        Documents the data pipeline behind viz-514.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-IND-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    by_name = {}
    for p in data:
        if p['value'] is None:
            continue
        cn = p['countryName']
        if cn not in by_name:
            by_name[cn] = {}
        by_name[cn][p['year']] = p['value']

    selected = ['France','Germany','Japan','China','India','Korea, Rep.','Brazil','Australia',
                'Canada','Italy','Bulgaria','Indonesia','Bangladesh','Ethiopia']

    result = []
    for c in selected:
        if c not in by_name:
            continue
        pts_c = [{'y': y, 'v': round(by_name[c][y], 1)} for y in range(1990, 2023) if y in by_name[c]]
        if len(pts_c) >= 25:
            label = c.replace('Korea, Rep.','South Korea')
            first_v = pts_c[0]['v']
            last_v = pts_c[-1]['v']
            change = last_v - first_v
            result.append({'n': label, 'pts': pts_c, 'change': round(change, 1)})
            print(f"{label}: {first_v}% -> {last_v}% ({change:+.1f}pp)")
    return result, by_name


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines with endpoint labels
        - **Year range**: 1990–2022 — captures post-Cold War deindustrialization and emerging market growth
        - **Color**: by direction of change — green for industrializing countries, warm tones for declining
        - **Highlights**: France lost 8.5pp of industrial share; Bangladesh and Ethiopia industrialized rapidly;
          China peaked ~2006 and has since declined; Bulgaria's dramatic deindustrialization post-1990
        """
    )
    return


@app.cell
def _(json, result):
    # Export for HTML inline
    export = [{'n': d['n'], 'pts': d['pts']} for d in result]
    print(json.dumps(export, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
