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
    # Nurses and Midwives per 1,000 People — Slope Chart Methodology

    Documents the data pipeline for viz-511: a slope chart comparing nursing
    workforce density around 1990 to the most recent year available (2022–2023).
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MED-NUMW-P3.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    print(f"Year range: {min(d['year'] for d in data)} – {max(d['year'] for d in data)}")
    return data, meta, raw


@app.cell
def _(data):
    agg_kw = ['Africa Eastern', 'Africa Western', 'Arab World', 'Caribbean', 'Central Europe', 'Early-demographic', 'East Asia', 'Euro area', 'Europe &', 'European Union', 'Fragile', 'Heavily indebted', 'High income', 'IBRD', 'IDA', 'Latin America', 'Least developed', 'Low &', 'Low income', 'Lower middle', 'Middle East', 'Middle income', 'North America', 'OECD', 'Other small', 'Pacific island', 'Post-demographic', 'Pre-demographic', 'Small states', 'South Asia', 'Sub-Saharan', 'Upper middle', 'World', 'Late-demographic', 'demographic', 'dividend', 'Blend']
    def is_country(name):
        return not any(kw in name for kw in agg_kw)

    country_data = [r for r in data if r['value'] is not None and is_country(r['countryName'])]
    print(f"Country-level rows: {len(country_data)}")
    return country_data, is_country


@app.cell
def _(country_data):
    early_by = {}
    late_by = {}
    for r in country_data:
        n = r['countryName']
        y = r['year']
        if 1988 <= y <= 1995:
            if n not in early_by or abs(y - 1990) < abs(early_by[n]['year'] - 1990):
                early_by[n] = r
        if y >= 2015:
            if n not in late_by or y > late_by[n]['year']:
                late_by[n] = r

    both = {n: {'early': early_by[n], 'late': late_by[n]} for n in early_by if n in late_by}
    print(f"Countries with both early and late data: {len(both)}")
    return both, early_by, late_by


@app.cell
def _(both, json, is_country):
    pairs = sorted(both.items(), key=lambda x: -x[1]['late']['value'])
    top12 = pairs[:12]
    bot10 = [p for p in pairs[-10:]]
    special_names = ['Korea, Rep.', 'Brazil', 'China', 'Indonesia', 'India']
    special = [(n, v) for n, v in both.items() if n in special_names]

    result = []
    seen = set()
    for n, v in top12 + bot10 + special:
        if n not in seen and is_country(n):
            seen.add(n)
            result.append({'n': n, 'a': round(v['early']['value'], 2), 'ay': v['early']['year'], 'b': round(v['late']['value'], 2), 'by': v['late']['year']})

    result.sort(key=lambda x: -x['b'])
    print(f"Final chart data: {len(result)} countries")
    print(json.dumps(result, separators=(',', ':')))
    return result, seen


if __name__ == "__main__":
    app.run()
