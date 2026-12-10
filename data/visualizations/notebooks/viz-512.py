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
    # Rural Electrification 1990 to 2024 — Slope Chart Methodology

    Documents the data pipeline for viz-512: a slope chart showing dramatic gains
    in rural electricity access across developing countries.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-ELC-ACCS-RU-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_kw = ['Africa Eastern', 'Africa Western', 'Arab World', 'Caribbean', 'Central Europe', 'Early-demographic', 'East Asia', 'Euro area', 'Europe &', 'European Union', 'Fragile', 'Heavily indebted', 'High income', 'IBRD', 'IDA', 'Latin America', 'Least developed', 'Low &', 'Low income', 'Lower middle', 'Middle East', 'Middle income', 'North America', 'OECD', 'Other small', 'Pacific island', 'Post-demographic', 'Pre-demographic', 'Small states', 'South Asia', 'Sub-Saharan', 'Upper middle', 'World', 'Late-demographic', 'demographic', 'dividend', 'Blend']
    def is_country(name):
        return not any(kw in name for kw in agg_kw)

    country_data = [r for r in data if r['value'] is not None and is_country(r['countryName'])]
    early_by = {}
    late_by = {}
    for r in country_data:
        n = r['countryName']
        y = r['year']
        if 1990 <= y <= 1992:
            if n not in early_by or abs(y-1990) < abs(early_by[n]['year']-1990):
                early_by[n] = r
        if y >= 2018:
            if n not in late_by or y > late_by[n]['year']:
                late_by[n] = r

    both = {n: {'a': early_by[n], 'b': late_by[n]} for n in early_by if n in late_by and is_country(n)}
    improved = {n: v for n, v in both.items() if v['a']['value'] < 70}
    pairs = sorted(improved.items(), key=lambda x: -(x[1]['b']['value'] - x[1]['a']['value']))
    print(f"Countries with <70% electrification in 1990 and large gains: {len(improved)}")
    print("Top gains:")
    for n, v in pairs[:5]:
        print(f"  {n}: {v['a']['value']:.1f}% -> {v['b']['value']:.1f}%")
    return both, country_data, improved, pairs


@app.cell
def _(json, pairs):
    import json as _json
    result = [{'n': n, 'a': round(v['a']['value'], 1), 'ay': v['a']['year'], 'b': round(v['b']['value'], 1), 'by': v['b']['year']} for n, v in pairs[:20]]
    print(_json.dumps(result, separators=(',', ':')))
    return (result,)


if __name__ == "__main__":
    app.run()
