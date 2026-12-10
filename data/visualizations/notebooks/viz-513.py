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
    # Female Life Expectancy 1960-2024 — Trend Lines Methodology

    Documents the data pipeline for viz-513: trend lines showing the rise in
    female longevity across 10 countries from 1960 to 2024.
    """)
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-LE00-FE-IN.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data, json):
    from collections import defaultdict
    agg_kw = ['Africa Eastern', 'Africa Western', 'Arab World', 'Caribbean', 'Central Europe', 'Early-demographic', 'East Asia', 'Euro area', 'Europe &', 'European Union', 'Fragile', 'Heavily indebted', 'High income', 'IBRD', 'IDA', 'Latin America', 'Least developed', 'Low &', 'Low income', 'Lower middle', 'Middle East', 'Middle income', 'North America', 'OECD', 'Other small', 'Pacific island', 'Post-demographic', 'Pre-demographic', 'Small states', 'South Asia', 'Sub-Saharan', 'Upper middle', 'World', 'Late-demographic', 'demographic', 'dividend', 'Blend']
    def is_country(name):
        return not any(kw in name for kw in agg_kw)

    by_country = defaultdict(list)
    for r in data:
        if r['value'] is not None and is_country(r['countryName']):
            by_country[r['countryName']].append(r)

    selected = ['Japan', 'France', 'Korea, Rep.', 'Kenya', 'Brazil', 'China', 'Indonesia', 'India', 'Ethiopia', 'Afghanistan']
    result = []
    for name in selected:
        if name in by_country:
            pts = sorted(by_country[name], key=lambda x: x['year'])
            sampled = [p for p in pts if p['year'] % 5 == 0]
            s = [round(p['value'], 1) for p in sampled]
            y0 = sampled[0]['year']
            last_pt = pts[-1]
            print(f"{name}: {y0}-{last_pt['year']}, {len(s)} points, final={last_pt['value']:.1f}")
            result.append({'n': name, 's': s, 'y0': y0, 'step': 5})

    print()
    print(json.dumps(result, separators=(',', ':')))
    return by_country, result, selected


if __name__ == "__main__":
    app.run()
