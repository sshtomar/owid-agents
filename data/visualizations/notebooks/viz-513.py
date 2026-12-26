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
        # Female Tobacco Use — Methodology

        Slope chart showing female smoking prevalence in 2000 vs 2022 for the
        20 countries with the highest rates in 2000. Documents a broad global decline
        with a few notable exceptions.
        """
    )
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
def _(data):
    AGGREGATES = {
        'Africa Eastern and Southern','Africa Western and Central','Arab World',
        'Caribbean small states','Central Europe and the Baltics','Early-demographic dividend',
        'East Asia & Pacific','East Asia & Pacific (IDA & IBRD countries)',
        'East Asia & Pacific (excluding high income)','Euro area','Europe & Central Asia',
        'Europe & Central Asia (IDA & IBRD countries)',
        'Europe & Central Asia (excluding high income)','European Union',
        'Fragility, Conflict, and Violence (FCV) situations',
        'Heavily indebted poor countries (HIPC)','High income','IBRD only',
        'IDA & IBRD total','IDA blend','IDA only','IDA total','Late-demographic dividend',
        'Latin America & Caribbean','Latin America & Caribbean (excluding high income)',
        'Latin America & the Caribbean (IDA & IBRD countries)',
        'Least developed countries: UN classification','Low & middle income','Low income',
        'Lower middle income','Middle East, North Africa, Afghanistan & Pakistan',
        'Middle East, North Africa, Afghanistan & Pakistan (IDA & IBRD)',
        'Middle East, North Africa, Afghanistan & Pakistan (excluding high income)',
        'Middle income','North America','OECD members','Other small states',
        'Pacific island small states','Post-demographic dividend','Pre-demographic dividend',
        'Small states','South Asia','South Asia (IDA & IBRD)','Sub-Saharan Africa',
        'Sub-Saharan Africa (IDA & IBRD countries)','Sub-Saharan Africa (excluding high income)',
        'Upper middle income','World'
    }
    real = [x for x in data if x['value'] is not None and x['countryName'] not in AGGREGATES]
    from collections import defaultdict
    by_country = defaultdict(list)
    for row in real:
        by_country[row['countryName']].append(row)
    c2000 = {c: next((r['value'] for r in v if r['year'] == 2000), None) for c, v in by_country.items()}
    c2022 = {c: next((r['value'] for r in v if r['year'] == 2022), None) for c, v in by_country.items()}
    both = {c: (c2000[c], c2022[c]) for c in c2000 if c2000[c] is not None and c2022[c] is not None}
    print(f"Countries with both 2000 and 2022 data: {len(both)}")
    return both, by_country, c2000, c2022, real


@app.cell
def _(both):
    top20 = sorted(both.items(), key=lambda x: -x[1][0])[:20]
    increasers = [(c, a, b) for c, (a, b) in top20 if b > a]
    print("Countries where female smoking increased:")
    for c, a, b in increasers:
        print(f"  {c}: {a:.1f}% -> {b:.1f}% (+{b-a:.1f} pp)")
    return (top20,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — 2000 vs 2022
        - **Country selection**: Top 20 by 2000 prevalence (all had >28% female smoking)
        - **Color**: Improvement magnitude; red for countries where prevalence rose
        - **Highlights**: Comoros 61%→3% most dramatic; Bulgaria and Andorra increased
        - **Story**: Even high-income Europe saw major declines; some Pacific islands remain high
        """
    )
    return


@app.cell
def _(json, top20):
    chart_data = [
        {"n": n.replace("Bosnia and Herzegovina", "Bosnia & Herz."),
         "a": round(a, 1), "b": round(b, 1)}
        for n, (a, b) in top20
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
