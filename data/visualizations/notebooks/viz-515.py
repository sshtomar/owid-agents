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
        # Primary School Access Gains (2000 vs 2019) — Methodology

        Slope chart: adjusted net primary enrollment rate for countries starting below 85%.
        Shows Sub-Saharan Africa's major education progress.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-TENR.json"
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
            'World','countries','income','dividend','demographic'}

    countries = {}
    for d in data:
        if d['value'] is None: continue
        name = d['countryName']
        if any(s in name for s in skip): continue
        if name not in countries:
            countries[name] = {}
        countries[name][d['year']] = round(d['value'], 1)

    slope = []
    for name, yrs in countries.items():
        yr_a = None
        yr_b = None
        for y in [2000, 2001, 2002, 2003]:
            if y in yrs:
                yr_a = (y, yrs[y])
                break
        for y in [2019, 2018, 2017, 2016, 2015]:
            if y in yrs:
                yr_b = (y, yrs[y])
                break
        if yr_a and yr_b and yr_a[1] < 85:
            slope.append({'n': name, 'a': yr_a[1], 'b': yr_b[1], 'ya': yr_a[0], 'yb': yr_b[0]})

    slope.sort(key=lambda x: x['a'])
    chart_data = [{'n': d['n'], 'a': d['a'], 'b': d['b']} for d in slope]
    print(f"Countries starting below 85%: {len(chart_data)}")
    for d in chart_data:
        print(f"  {d['n']}: {d['a']} -> {d['b']} ({d['b']-d['a']:+.1f}pp)")
    return (chart_data,)


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
