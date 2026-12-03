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
        # Decline of Informal Family Work (1991–2024) — Methodology

        Trend lines showing contributing family workers as % of employment by region.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SL-FAM-WORK-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    targets = {
        'Sub-Saharan Africa': 'Sub-Saharan Africa',
        'South Asia': 'South Asia',
        'East Asia & Pacific': 'East Asia & Pacific',
        'Middle East & North Africa': 'Middle East & North Africa',
        'Latin America & Caribbean': 'Latin America & Carib.',
        'Europe & Central Asia': 'Europe & Central Asia',
        'High income': 'High income',
        'World': 'World'
    }

    series = {}
    for d in data:
        if d['value'] is None: continue
        name = d['countryName']
        if name in targets:
            label = targets[name]
            if label not in series:
                series[label] = {}
            series[label][d['year']] = round(d['value'], 1)

    result = []
    for label, yrs in series.items():
        pts = [(y, v) for y, v in sorted(yrs.items()) if y >= 1991]
        result.append({'n': label, 'pts': [{'y': y, 'v': v} for y, v in pts]})

    for s in result:
        last = s['pts'][-1]
        print(f"{s['n']}: 1991→{last['y']} ({last['v']}%)")

    return (result,)


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
