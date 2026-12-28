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
        # Energy Independence Spectrum — Bar Chart 2022

        Documents the data pipeline behind viz-513.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EG-IMP-CONS-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    aggregates = ['World','income','region','IBRD','IDA','Euro','OECD','Pacific','Africa','America',
                  'Asia','Europe','Caribbean','Middle','Arab','Central','Fragile','dividend',
                  'development','South Asia','East Asia','North America','Sub-Saharan','Latin America','Heavily']

    def is_real(name):
        return not any(a in name for a in aggregates)

    # Filter out FCV aggregate by checking specific string too
    pts_2022 = [p for p in data
                if p['value'] is not None and p['year'] == 2022
                and is_real(p['countryName'])
                and 'Conflict' not in p['countryName']]
    pts_2022.sort(key=lambda x: x['value'], reverse=True)
    print(f"Countries in 2022: {len(pts_2022)}")
    for p in pts_2022:
        print(f"  {p['countryName']}: {round(p['value'],1)}%")
    return pts_2022,


@app.cell
def _(json, pts_2022):
    # Select ~35 countries: top importers + top exporters
    top_importers = pts_2022[:18]
    top_exporters = pts_2022[-16:]
    combined = top_importers + top_exporters

    def relabel(name):
        return (name
                .replace('Hong Kong SAR, China', 'Hong Kong')
                .replace('Iran, Islamic Rep.', 'Iran')
                .replace('Korea, Rep.', 'South Korea')
                .replace('Congo, Rep.', 'Congo')
                .replace('Egypt, Arab Rep.', 'Egypt'))

    bar_data = [{'n': relabel(p['countryName']), 'v': round(p['value'], 1)} for p in combined]
    # Remove duplicates preserving order
    seen = set()
    final = []
    for d in bar_data:
        if d['n'] not in seen:
            seen.add(d['n'])
            final.append(d)

    final.sort(key=lambda x: x['v'], reverse=True)
    print(f"Final: {len(final)} countries")
    print(json.dumps(final, separators=(',', ':')))
    return final,


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Diverging bar chart — positive = net importer, negative = net exporter
        - **Year**: 2022 (most recent year with broad coverage)
        - **Country selection**: 18 largest net importers + 16 largest net exporters
        - **Color**: Blue tones for importers, green tones for exporters
        - **Highlights**: Japan (90%) and South Korea (85%) among most energy-dependent large economies;
          Congo, Angola, Equatorial Guinea are massive net exporters
        """
    )
    return


if __name__ == "__main__":
    app.run()
