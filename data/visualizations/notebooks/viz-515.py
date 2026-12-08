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
        # Primary School Repetition Rate — Methodology

        This notebook documents the data pipeline behind viz-515.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-REPT-ZS.json"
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

    result = []
    for country, ydata in country_years.items():
        years = sorted(ydata.keys())
        if len(years) >= 15 and years[-1] >= 2015:
            y0 = years[0]
            late = ydata[years[-1]]
            series = [round(ydata[y], 1) for y in years]
            result.append({'n': country, 's': series, 'y0': y0,
                           'e': round(ydata[years[0]], 1), 'l': round(late, 1)})

    result.sort(key=lambda x: -x['l'])
    selected = result[:36]
    print(f"Selected {len(selected)} countries for 6x6 sparkline grid")
    total_pts = sum(len(r['s']) for r in selected)
    print(f"Total data points: {total_pts}")
    return country_years, is_country, pts, result, selected, total_pts


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Sparkline grid — 36 cells in a 6×6 grid, each showing a country's trend
        - **Country selection**: Top 36 countries by most recent repetition rate among those with ≥15 years of data and final year ≥2015
        - **Sort order**: Highest recent rate first — Burundi (25.7%), Chad (16.8%), Comoros (16.0%)
        - **Highlights**: Belgium dropped from 23.7% to 2.2% (a stark 1990s reform); Cambodia fell from 26.9% to 6.4%; India went from 20.8% to 0.6% (near-elimination). Central African holdouts (Burundi, Chad, Benin) remain above 15%.
        """
    )
    return


@app.cell
def _(json, selected):
    print(json.dumps(selected, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
