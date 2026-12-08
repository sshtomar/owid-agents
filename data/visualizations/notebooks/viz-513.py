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

        This notebook documents the data pipeline behind viz-513.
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
    from collections import defaultdict
    aggregate_keywords = ['World', 'Africa', 'Asia', 'Europe', 'America', 'Arab', 'OECD',
                           'IBRD', 'IDA', 'income', 'dividend', 'states', 'Euro area',
                           'fragil', 'Central ', 'East ', 'South ', 'West ', 'North ',
                           'Pacific', 'Caribbean', 'Middle', 'Latin', 'Sub-Saharan',
                           'developing', 'Heavily', 'blend', 'Conflict']
    def is_country(name):
        return not any(kw.lower() in name.lower() for kw in aggregate_keywords)

    pts = [p for p in data if p['value'] is not None and is_country(p['countryName'])]
    country_years = defaultdict(dict)
    for p in pts:
        country_years[p['countryName']][p['year']] = p['value']

    pairs = []
    for country, ydata in country_years.items():
        before_yr = None
        after_yr = None
        for y in [2000, 2001, 2002]:
            if y in ydata:
                before_yr = y
                break
        for y in [2023, 2022, 2021, 2020]:
            if y in ydata:
                after_yr = y
                break
        if before_yr and after_yr:
            pairs.append({'n': country, 'a': round(ydata[before_yr], 2), 'b': round(ydata[after_yr], 2)})

    pairs.sort(key=lambda x: -x['a'])
    selected = pairs[:25]
    print(f"Selected {len(selected)} countries")
    return country_years, is_country, pairs, pts, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — comparing two time points (2000 vs 2020) across high-risk countries
        - **Country selection**: Top 25 by year-2000 value (highest risk countries)
        - **Highlights**: Afghanistan fell from 10.17% to 2.47%; Ethiopia from 5.31% to 0.79%; Bangladesh from 1.93% to 0.26%. Congo, Dem. Rep. showed the smallest improvement (3.56% to 2.46%).
        - **Metric**: This is distinct from the maternal mortality rate — it represents the cumulative probability that a 15-year-old girl will die from maternal causes in her lifetime, accounting for fertility rates.
        """
    )
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
