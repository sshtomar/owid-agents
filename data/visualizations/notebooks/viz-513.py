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
        # The Gender Gap in Tobacco Use — Methodology

        Scatter plot of male vs female smoking rates by country,
        combining two World Bank datasets.
        """
    )
    return


@app.cell
def _(json, mo):
    fe_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-PRV-SMOK-FE.json"
    ma_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-PRV-SMOK-MA.json"
    fe_raw = json.loads(fe_path.read_text())
    ma_raw = json.loads(ma_path.read_text())
    fe_data = fe_raw["data"]
    ma_data = ma_raw["data"]
    print(f"Female dataset: {len(fe_data)} points")
    print(f"Male dataset: {len(ma_data)} points")
    return fe_data, fe_raw, ma_data, ma_path, ma_raw


@app.cell
def _(fe_data, ma_data):
    def is_country(name):
        aggregates = [
            'income', 'South Asia', 'Africa', 'Americas', 'Euro area', 'Europe', 'Asia Pacific',
            'World', 'OECD', 'fragile', 'states', 'blend', 'total', 'IDA', 'IBRD',
            'classified', 'dividend', 'developing', 'Least ', 'situations', 'region',
            'Arab World', 'Middle East', 'Caribbean', 'Pacific', 'Central ', 'East Asia',
            'Heavily indebted', 'Sub-Saharan', 'Latin America', 'North America'
        ]
        for a in aggregates:
            if a.lower() in name.lower():
                return False
        return True

    def get_closest(data, target=2022):
        closest = {}
        for r in data:
            cn = r['countryName']
            if cn not in closest or abs(r['year'] - target) < abs(closest[cn]['year'] - target):
                closest[cn] = r
        return closest

    fe_latest = {cn: v for cn, v in get_closest(fe_data).items()
                 if is_country(cn) and v['year'] >= 2015}
    ma_latest = {cn: v for cn, v in get_closest(ma_data).items()
                 if is_country(cn) and v['year'] >= 2015}

    both = {cn for cn in fe_latest if cn in ma_latest}
    scatter = [{'n': cn, 'f': round(fe_latest[cn]['value'], 1), 'm': round(ma_latest[cn]['value'], 1)}
               for cn in both]
    scatter.sort(key=lambda x: -(x['m'] - x['f']))

    gaps = [d['m'] - d['f'] for d in scatter]
    print(f"Countries with both datasets: {len(scatter)}")
    print(f"Gender gap range: {min(gaps):.1f} to {max(gaps):.1f} pp")
    print(f"Countries where women smoke more: {sum(1 for d in scatter if d['f'] > d['m'])}")
    return both, fe_latest, gaps, ma_latest, scatter


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Scatter plot — reveals the relationship between two continuous variables
        - **X-axis**: Male smoking rate; **Y-axis**: Female smoking rate
        - **Parity line**: 45-degree dashed line shows where female = male rates
        - **Color encoding**: Gap size (male minus female), from orange (large gap) to dark green (near parity)
        - **Country selection**: All 80 countries with both datasets available (2015–2024)
        - **Highlights**: Indonesia (gap 56 pp), Azerbaijan (38.5 pp); Andorra is the only country where women smoke more
        """
    )
    return


@app.cell
def _(json, scatter):
    print(json.dumps(scatter, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
