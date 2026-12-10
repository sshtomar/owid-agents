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
    mo.md("""
    # Female Tobacco Smoking Rate 2000 vs Recent — Slope Chart Methodology

    Documents the data pipeline for viz-515: a slope chart comparing female
    tobacco smoking prevalence in 2000 to the most recent year (2022-2024).
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-PRV-SMOK-FE.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, json):
    agg_kw = ['Africa Eastern', 'Africa Western', 'Arab World', 'Caribbean', 'Central Europe', 'Early-demographic', 'East Asia', 'Euro area', 'Europe &', 'European Union', 'Fragile', 'Heavily indebted', 'High income', 'IBRD', 'IDA', 'Latin America', 'Least developed', 'Low &', 'Low income', 'Lower middle', 'Middle East', 'Middle income', 'North America', 'OECD', 'Other small', 'Pacific island', 'Post-demographic', 'Pre-demographic', 'Small states', 'South Asia', 'Sub-Saharan', 'Upper middle', 'World', 'Late-demographic', 'demographic', 'dividend', 'Blend']
    skip = ['Andorra', 'Guam', 'British Virgin Islands', 'San Marino', 'Liechtenstein']
    def is_country(name):
        if any(kw in name for kw in agg_kw):
            return False
        if name in skip:
            return False
        return True

    country_data = [r for r in data if r['value'] is not None and is_country(r['countryName'])]
    early = {}
    late = {}
    for r in country_data:
        n = r['countryName']
        y = r['year']
        if 2000 <= y <= 2002:
            if n not in early or abs(y-2000) < abs(early[n]['year']-2000):
                early[n] = r
        if y >= 2020:
            if n not in late or y > late[n]['year']:
                late[n] = r

    both = {n: {'a': early[n], 'b': late[n]} for n in early if n in late}
    pairs = sorted(both.items(), key=lambda x: -x[1]['a']['value'])
    decliners = sorted(both.items(), key=lambda x: x[1]['a']['value'] - x[1]['b']['value'], reverse=True)

    result = []
    seen = set()
    for n, v in pairs[:15]:
        seen.add(n)
        result.append({'n': n, 'a': round(v['a']['value'], 1), 'b': round(v['b']['value'], 1)})
    for n, v in decliners:
        if n not in seen and len(result) < 25:
            seen.add(n)
            result.append({'n': n, 'a': round(v['a']['value'], 1), 'b': round(v['b']['value'], 1)})

    result.sort(key=lambda x: -x['a'])
    print(f"Final chart: {len(result)} countries")
    print(json.dumps(result, separators=(',', ':')))
    return both, country_data, decliners, early, late, pairs, result


if __name__ == "__main__":
    app.run()
