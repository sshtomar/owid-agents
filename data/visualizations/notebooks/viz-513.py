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
        # Coastal Flood Zone Exposure — Methodology

        Bar chart of countries by share of population living below 5m elevation.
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
    skip = {'Africa','Arab','Asia','Caribbean','Central Europe','Early-','East Asia','Europe',
            'Euro area','Fragile','Heavily','High income','IBRD','IDA','Latin America','Least',
            'Low income','Lower-middle','Middle East','Middle income','North America','OECD',
            'Other small','Pacific island','Small states','South Asia','Sub-Saharan','Upper-middle',
            'World','countries','income'}

    countries = {}
    for d in data:
        if d['value'] is None: continue
        name = d['countryName']
        if any(s in name for s in skip): continue
        if name not in countries:
            countries[name] = {}
        countries[name][d['year']] = d['value']

    latest = {}
    for name, yrs in countries.items():
        latest_yr = max(yrs.keys())
        latest[name] = round(yrs[latest_yr], 1)

    top20 = sorted(latest.items(), key=lambda x: -x[1])[:20]
    chart_data = [{'n': n, 'v': v} for n, v in top20]
    print(f"Top 20 countries by coastal exposure:")
    for d in chart_data:
        print(f"  {d['n']}: {d['v']}%")
    return (chart_data,)


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
