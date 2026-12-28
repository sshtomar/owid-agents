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
        # Services Value Added (% of GDP) — Slope Chart 2000 vs 2022

        This notebook documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NV-SRV-TOTL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Filter to real countries with values in both 2000 and 2022
    aggregates = ['World','income','region','IBRD','IDA','Euro','OECD','Pacific','Africa','America',
                  'Asia','Europe','Caribbean','Middle','Arab','Central','Fragile','dividend',
                  'development','South Asia','East Asia','North America','Sub-Saharan','Latin America','Heavily']

    def is_real(name):
        return not any(a in name for a in aggregates)

    by_name = {}
    for p in data:
        if p['value'] is None:
            continue
        cn = p['countryName']
        if cn not in by_name:
            by_name[cn] = {}
        by_name[cn][p['year']] = p['value']

    selected = ['France','Germany','Japan','China','India','Korea, Rep.','Brazil','Australia',
                'Canada','Italy','Bulgaria','Indonesia','Argentina','Colombia','Bangladesh',
                'Ethiopia','Egypt, Arab Rep.','Iran, Islamic Rep.','Kazakhstan','Chile']

    slope_data = []
    for c in selected:
        cn = by_name.get(c, {})
        if 2000 in cn and 2022 in cn:
            a = round(cn[2000], 1)
            b = round(cn[2022], 1)
            label = (c.replace('Korea, Rep.','South Korea')
                      .replace('Egypt, Arab Rep.','Egypt')
                      .replace('Iran, Islamic Rep.','Iran'))
            slope_data.append({'n': label, 'a': a, 'b': b})

    slope_data.sort(key=lambda x: x['b'])
    print(f"Countries: {len(slope_data)}")
    for d in slope_data:
        print(f"  {d['n']}: {d['a']} -> {d['b']} ({d['b']-d['a']:+.1f})")
    return slope_data, by_name, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — ideal for comparing two time points across many entities
        - **Year selection**: 2000 vs 2022 — wide 22-year window showing structural economic change
        - **Country selection**: 20 diverse economies covering all world regions
        - **Color**: by change magnitude — highlights China's exceptional +14.6pp shift
        - **Highlights**: China's dramatic servicification; most rich economies stagnated near 65-72%
        """
    )
    return


@app.cell
def _(json, slope_data):
    print(json.dumps(slope_data, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
