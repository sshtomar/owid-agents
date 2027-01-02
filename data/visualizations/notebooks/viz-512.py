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
        # Anemia Among Pregnant Women — Methodology

        Documents the data pipeline behind viz-512.
        Uses wb--SH-PRG-ANEM (Prevalence of anemia among pregnant women, %).
        Slope chart showing 2000 vs 2022 for 20 high-burden countries (>=40% in 2022).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-PRG-ANEM.json"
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
               'development','South Asia','FCV','Conflict','demographic']
    by_country = {}
    for d in data:
        c = d['countryName']
        if d['value'] is None: continue
        if any(kw.lower() in c.lower() for kw in exclude): continue
        if len(d['country']) != 2: continue
        by_country.setdefault(c, {})[d['year']] = d['value']

    result = []
    for c, yvals in by_country.items():
        v2000 = yvals.get(2000) or yvals.get(2001)
        v2022 = yvals.get(2022) or yvals.get(2021) or yvals.get(2023)
        if v2000 and v2022 and v2022 >= 25:
            result.append({'n': c, 'a': round(v2000, 1), 'b': round(v2022, 1)})

    result.sort(key=lambda x: x['b'], reverse=True)
    result = result[:20]
    print(f"Countries: {len(result)}")
    for r in result:
        print(f"  {r['n']}: {r['a']}% -> {r['b']}%")
    return result, by_country, exclude


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart (2000 vs 2022) showing whether high-burden countries improved
        - **Country selection**: 20 countries with >=25% anemia in 2022, sorted by 2022 rate
        - **Highlights**: Benin highest at 60%, India shows large absolute burden despite improvement
        - **Color**: Red for worsening, green for improvement
        """
    )
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
