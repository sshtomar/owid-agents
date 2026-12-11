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
        # Women in Ministerial Positions — Methodology

        Trend lines showing % of ministerial seats held by women, 2005–2024.
        Source: World Bank SG.GEN.MNST.ZS
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SG-GEN-MNST-ZS.json"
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
    from collections import defaultdict
    by_country = defaultdict(dict)
    for p in data:
        if p['country'] not in agg_codes and p['value'] is not None:
            by_country[p['countryName']][p['year']] = round(p['value'], 1)
    countries_2024 = {c: d[2024] for c, d in by_country.items() if 2024 in d}
    sorted_2024 = sorted(countries_2024.items(), key=lambda x: x[1], reverse=True)
    print(f"Countries with 2024 data: {len(sorted_2024)}")
    print("Top 10 in 2024:", sorted_2024[:10])
    return by_country, countries_2024, sorted_2024


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows trajectory over time for multiple countries
        - **Country selection**: Top achievers (Finland, Iceland, Estonia), Latin America (Chile, Colombia),
          Anglosphere (Canada, Australia), major economies (France, Belgium, Ethiopia), laggards (India, Japan, China, Hungary, Azerbaijan)
        - **Color**: By 2024 value (green = high representation, red = low)
        - **Key story**: Nordic+Baltic countries made large gains; Japan, China, India, Azerbaijan stagnate near bottom
        """
    )
    return


@app.cell
def _(by_country, json):
    selected = ['Finland','Iceland','Estonia','Chile','Australia','Colombia','Canada','Ethiopia',
                'Belgium','France','India','China','Japan','Hungary','Bulgaria','Azerbaijan']
    chart_data = []
    for c in selected:
        if c not in by_country:
            continue
        series = {y: v for y, v in by_country[c].items() if 2005 <= y <= 2024}
        if len(series) >= 5:
            chart_data.append({'n': c, 'pts': [{'y': y, 'v': v} for y, v in sorted(series.items())]})
    print(json.dumps(chart_data, separators=(",", ":")))
    return chart_data, selected


if __name__ == "__main__":
    app.run()
