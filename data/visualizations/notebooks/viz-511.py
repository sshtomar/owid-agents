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
        # Low-Birthweight Babies (2000 vs 2020) — Methodology

        Slope chart comparing share of newborns under 2.5 kg, top 20 high-burden countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-STA-BRTW-ZS.json"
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

    slope = []
    for name, yrs in countries.items():
        yr_a = None
        yr_b = None
        for y in [2000, 2001, 2002]:
            if y in yrs:
                yr_a = (y, yrs[y])
                break
        for y in [2020, 2019, 2018]:
            if y in yrs:
                yr_b = (y, yrs[y])
                break
        if yr_a and yr_b:
            slope.append({'n': name, 'a': round(yr_a[1], 1), 'b': round(yr_b[1], 1)})

    slope.sort(key=lambda x: -x['a'])
    chart_data = slope[:20]
    print(f"Top 20 countries by burden: {len(chart_data)}")
    return (chart_data,)


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
