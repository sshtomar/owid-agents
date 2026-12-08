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
        # Women as Unpaid Family Workers — Methodology

        This notebook documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SL-FAM-WORK-FE-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    aggregate_keywords = ['World', 'Africa', 'Asia', 'Europe', 'America', 'Arab', 'OECD',
                           'IBRD', 'IDA', 'income', 'dividend', 'states', 'Euro area',
                           'fragil', 'Central ', 'East ', 'South ', 'West ', 'North ',
                           'Pacific', 'Caribbean', 'Middle', 'Latin', 'Sub-Saharan',
                           'developing', 'Heavily', 'blend', 'Conflict']
    def is_country(name):
        return not any(kw.lower() in name.lower() for kw in aggregate_keywords)
    pts = [p for p in data if p['value'] is not None and is_country(p['countryName'])]
    print(f"Individual country points: {len(pts)}")
    return is_country, pts


@app.cell
def _(pts):
    from collections import defaultdict
    country_years = defaultdict(dict)
    for p in pts:
        country_years[p['countryName']][p['year']] = p['value']

    pairs = []
    for country, ydata in country_years.items():
        before_yr = None
        after_yr = None
        for y in [1995, 1996, 1997, 1998, 1999, 2000, 2001, 2002]:
            if y in ydata:
                before_yr = y
                break
        for y in [2023, 2022, 2021, 2020, 2019, 2018]:
            if y in ydata:
                after_yr = y
                break
        if before_yr and after_yr:
            pairs.append({'n': country, 'a': round(ydata[before_yr], 1), 'b': round(ydata[after_yr], 1)})

    pairs.sort(key=lambda x: -x['a'])
    selected = pairs[:25]
    print(f"Selected {len(selected)} countries for slope chart")
    return country_years, pairs, selected


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — compares two time points across many entities
        - **Country selection**: Top 25 by initial (mid-1990s) value to show countries with the highest informal female labour burden
        - **Time range**: Mid-1990s (first available) to ~2020 (most recent)
        - **Highlights**: Bangladesh fell from 73.8% to 12.4% (dramatic garment industry formalisation); India barely moved (36.2% to 35.3%); Afghanistan remains highest at 69.2%
        """
    )
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
