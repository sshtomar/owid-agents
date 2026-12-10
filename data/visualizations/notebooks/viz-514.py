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
    # Agricultural Land Share 1961 vs 2024 — Slope Chart Methodology

    Documents the data pipeline for viz-514: a slope chart comparing agricultural
    land as a share of total land area in 1961 versus 2024 for countries with
    the largest changes.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--AG-LND-AGRI-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, json):
    agg_kw = ['Africa Eastern', 'Africa Western', 'Arab World', 'Caribbean', 'Central Europe', 'Early-demographic', 'East Asia', 'Euro area', 'Europe &', 'European Union', 'Fragile', 'Heavily indebted', 'High income', 'IBRD', 'IDA', 'Latin America', 'Least developed', 'Low &', 'Low income', 'Lower middle', 'Middle East', 'Middle income', 'North America', 'OECD', 'Other small', 'Pacific island', 'Post-demographic', 'Pre-demographic', 'Small states', 'South Asia', 'Sub-Saharan', 'Upper middle', 'World', 'Late-demographic', 'demographic', 'dividend', 'Blend']
    small_islands = ['Bermuda', 'Guam', 'Faroe Islands', 'British Virgin Islands', 'Andorra', 'San Marino', 'Monaco', 'Liechtenstein', 'Malta', 'Comoros', 'Kiribati', 'Maldives', 'Tuvalu', 'Nauru', 'Palau', 'Marshall Islands', 'Micronesia', 'Saint Kitts', 'Dominica', 'Grenada', 'Barbados', 'Antigua']
    def is_country(name):
        if any(kw in name for kw in agg_kw):
            return False
        if any(si in name for si in small_islands):
            return False
        return True

    country_data = [r for r in data if r['value'] is not None and is_country(r['countryName'])]
    early_by = {}
    late_by = {}
    for r in country_data:
        n = r['countryName']
        y = r['year']
        if 1961 <= y <= 1965:
            if n not in early_by or y < early_by[n]['year']:
                early_by[n] = r
        if y >= 2018:
            if n not in late_by or y > late_by[n]['year']:
                late_by[n] = r

    both = {n: {'a': early_by[n], 'b': late_by[n]} for n in early_by if n in late_by}
    changes = [(n, v, round(v['b']['value'] - v['a']['value'], 1)) for n, v in both.items()]
    decreasers = sorted(changes, key=lambda x: x[2])[:12]
    increasers = sorted(changes, key=lambda x: -x[2])[:12]

    result = []
    seen = set()
    for n, v, c in decreasers + increasers:
        if n not in seen:
            seen.add(n)
            result.append({'n': n, 'a': round(v['a']['value'], 1), 'ay': v['a']['year'], 'b': round(v['b']['value'], 1), 'by': v['b']['year'], 'c': c})
    result.sort(key=lambda x: x['c'])
    print(f"Final chart: {len(result)} countries")
    print(json.dumps(result, separators=(',', ':')))
    return both, changes, country_data, decreasers, increasers, result


if __name__ == "__main__":
    app.run()
