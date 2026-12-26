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
        # Lifetime Risk of Maternal Death — Methodology

        Slope chart showing the probability that a 15-year-old girl will die from a
        maternal cause, comparing 1990 to 2020 for the 20 highest-risk countries in 1990.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK-ZS.json"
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
    c1990 = {c: next((r['value'] for r in v if r['year'] == 1990), None) for c, v in by_country.items()}
    c2020 = {c: next((r['value'] for r in v if r['year'] == 2020), None) for c, v in by_country.items()}
    both = {c: (c1990[c], c2020[c]) for c in c1990 if c1990[c] is not None and c2020[c] is not None}
    print(f"Countries with both 1990 and 2020 data: {len(both)}")
    return both, by_country, c1990, c2020, real


@app.cell
def _(both):
    top20 = sorted(both.items(), key=lambda x: -x[1][0])[:20]
    values_1990 = [v[0] for _, v in top20]
    values_2020 = [v[1] for _, v in top20]
    print(f"1990 range: {min(values_1990):.2f}% - {max(values_1990):.2f}%")
    print(f"2020 range: {min(values_2020):.2f}% - {max(values_2020):.2f}%")
    print("Notable outlier: Central African Republic went from 5.28% to 7.70% (worsened)")
    return top20, values_1990, values_2020


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — two time points (1990, 2020) with connecting lines
        - **Country selection**: Top 20 by 1990 lifetime risk; all sub-Saharan Africa
        - **Color encoding**: Improvement magnitude (pp drop); red for the one country that worsened
        - **Highlight**: Central African Republic uniquely reversed course (conflict-driven)
        """
    )
    return


@app.cell
def _(json, top20):
    chart_data = [
        {"n": n.replace("Central African Republic", "Central African Rep."),
         "a": round(a, 2), "b": round(b, 2)}
        for n, (a, b) in top20
    ]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
