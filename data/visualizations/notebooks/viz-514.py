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
        # Freshwater for Agriculture — Methodology

        Horizontal bar chart showing agricultural share of freshwater withdrawals (%), 2022.
        Source: World Bank ER.H2O.FWAG.ZS
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--ER-H2O-FWAG-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_codes = {'ZH','ZI','1A','S3','B8','V2','Z4','4E','T4','XC','Z7','7E','T7','EU','F2','XE','XD','XF',
                 'ZT','XH','XI','XG','V3','ZJ','XJ','T2','XL','XO','XM','XN','ZQ','XQ','T3','XP','XU',
                 'OE','S4','S2','V4','V1','S1','8S','T5','ZG','ZF','T6','XT','1W'}
    countries = [p for p in data if p['country'] not in agg_codes and p['value'] is not None]
    latest = {}
    for p in countries:
        cn = p['countryName']
        if cn not in latest or p['year'] > latest[cn][0]:
            latest[cn] = (p['year'], round(p['value'], 1))
    sorted_v = sorted(latest.items(), key=lambda x: x[1][1], reverse=True)
    print(f"Countries with data: {len(sorted_v)}")
    print(f"Value range: {sorted_v[-1][1][1]}% - {sorted_v[0][1][1]}%")
    return countries, latest, sorted_v


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — best for ranked cross-sectional comparison
        - **Country selection**: Top 15 (highest agricultural water use) + Bottom 10 (lowest)
        - **Color**: Sequential warm ramp by value level
        - **Key story**: Arid/semi-arid countries with large irrigation sectors (Afghanistan, Eritrea,
          India) dedicate 85-98% of water to farming; cold/rainy industrial nations (Belgium, Iceland, Estonia) barely use water for agriculture
        """
    )
    return


@app.cell
def _(json, sorted_v):
    top15 = [{'n': c.replace('Iran, Islamic Rep.', 'Iran'), 'v': v} for c, (y, v) in sorted_v[:15]]
    bot10 = [{'n': c, 'v': v} for c, (y, v) in sorted_v[-10:]]
    chart_data = top15 + bot10
    print(json.dumps(chart_data, separators=(",", ":")))
    return bot10, chart_data, top15


if __name__ == "__main__":
    app.run()
