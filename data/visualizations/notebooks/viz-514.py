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
        # Survival to 65 Gender Gap (2022) — Methodology

        Scatter plot: female vs male survival to age 65 across 104 countries in 2022.
        Every country plots above the diagonal — women survive at higher rates everywhere.
        """
    )
    return


@app.cell
def _(json, mo):
    fe_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-TO65-FE-ZS.json"
    ma_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-TO65-MA-ZS.json"
    fe_raw = json.loads(fe_path.read_text())
    ma_raw = json.loads(ma_path.read_text())
    fe_data = fe_raw["data"]
    ma_data = ma_raw["data"]
    print(f"Female: {len(fe_data)} pts, Male: {len(ma_data)} pts")
    return fe_data, ma_data


@app.cell
def _(fe_data, ma_data):
    skip = {'Africa','Arab','Asia','Caribbean','Central Europe','Early-','East Asia','Europe',
            'Euro area','Fragile','Heavily','High income','IBRD','IDA','Latin America','Least',
            'Low income','Lower-middle','Middle East','Middle income','North America','OECD',
            'Other small','Pacific island','Small states','South Asia','Sub-Saharan','Upper-middle',
            'World','countries','income','dividend'}

    fem2022 = {}
    for d in fe_data:
        if d['value'] is not None and d['year'] == 2022:
            name = d['countryName']
            if any(s in name for s in skip): continue
            fem2022[name] = round(d['value'], 1)

    mal2022 = {}
    for d in ma_data:
        if d['value'] is not None and d['year'] == 2022:
            name = d['countryName']
            if any(s in name for s in skip): continue
            mal2022[name] = round(d['value'], 1)

    chart_data = []
    for name in fem2022:
        if name in mal2022:
            chart_data.append({'n': name, 'f': fem2022[name], 'm': mal2022[name]})

    chart_data.sort(key=lambda x: x['m'])
    print(f"Countries: {len(chart_data)}")
    gaps = [d['f'] - d['m'] for d in chart_data]
    print(f"Gender gap range: {min(gaps):.1f} to {max(gaps):.1f} pp")
    return (chart_data,)


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
