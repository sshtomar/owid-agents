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
        # Male Suicide Mortality Rate — Methodology

        Documents the data pipeline behind viz-514.
        Uses wb--SH-STA-SUIC-MA-P5 (Suicide mortality rate, male, per 100,000 male population).
        Trend lines for 14 highest-rate countries, 2000-2021. The story: Eastern Europe
        started catastrophically high but has improved dramatically; Korea has worsened.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-STA-SUIC-MA-P5.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    exclude = ['World','Africa','Asia','Europe','OECD','income','dividend','Arab','Euro',
               'Caribbean','Pacific','Latin','Sub-Saharan','East Asia','Middle East',
               'North America','IDA','IBRD','Heavily','Least','Small','states',
               'development','South Asia','FCV','Conflict','demographic','Fragile']
    by_country = {}
    for d in data:
        c = d['countryName']
        if d['value'] is None: continue
        if any(kw.lower() in c.lower() for kw in exclude): continue
        if len(d['country']) != 2: continue
        by_country.setdefault(c, {})[d['year']] = d['value']

    latest = {c: yvals.get(2021) or yvals.get(2020) for c, yvals in by_country.items() if yvals.get(2021) or yvals.get(2020)}
    top14 = sorted(latest.items(), key=lambda x: x[1], reverse=True)[:14]
    target = [c for c, _ in top14]

    result = []
    for c in target:
        pts = [{'y': yr, 'v': round(by_country[c][yr], 2)} for yr in sorted(by_country[c].keys())]
        result.append({'n': c, 'pts': pts})
    result.sort(key=lambda x: x['pts'][-1]['v'], reverse=True)

    print(f"Countries: {len(result)}")
    for r in result:
        vs = [p['v'] for p in r['pts']]
        print(f"  {r['n']}: {min(vs):.1f}-{max(vs):.1f} (2021: {r['pts'][-1]['v']})")
    return result, by_country, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — each country's trajectory from 2000-2021
        - **Country selection**: 14 countries with highest 2021 male suicide rate
        - **Color**: By 2021 level (red=highest, green=lower-but-still-high)
        - **Highlights**: Belarus fell from 72 to 27.7; Korea rose from 20 to 38; Eswatini surged
        """
    )
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
