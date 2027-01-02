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
        # Male Adult Literacy Rate — Methodology

        Documents the data pipeline behind viz-513.
        Uses wb--SE-ADT-LITR-MA-ZS (Literacy rate, adult male, % of males ages 15+).
        Slope chart: 1990 vs most recent year for 14 countries below 97% in latest year.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-ADT-LITR-MA-ZS.json"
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

    result = []
    for c, yvals in by_country.items():
        yr_end = max(yvals.keys())
        if yr_end < 2010: continue
        v_end = yvals[yr_end]
        if v_end >= 97: continue
        v_start = yvals.get(1990) or yvals.get(1991) or yvals.get(1992) or yvals.get(1993)
        if v_start is None: continue
        result.append({'n': c, 'a': round(v_start, 1), 'b': round(v_end, 1), 'yr_b': yr_end})

    result.sort(key=lambda x: x['b'])
    print(f"Countries: {len(result)}")
    for r in result:
        print(f"  {r['n']}: {r['a']}% (1990) -> {r['b']}% ({r['yr_b']})")
    return result, by_country, exclude


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart showing 1990 vs latest year for male literacy
        - **Country selection**: Countries with <97% male literacy in latest year and 1990 data
        - **Highlights**: Chad at 44.5%, Burkina Faso at 48.7% despite gains from very low base
        - **Color**: Orange-to-green gradient by current rate
        """
    )
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
