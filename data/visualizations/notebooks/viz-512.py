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
        # Stock Market Capitalization (% of GDP) — Bar Chart 2023

        Documents the data pipeline behind viz-512.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--CM-MKT-LCAP-GD-ZS.json"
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

    pts_2023 = [(p['countryName'], round(p['value'], 1))
                for p in data if p['value'] is not None and p['year'] == 2023 and is_real(p['countryName'])]
    pts_2023.sort(key=lambda x: x[1], reverse=True)
    print("2023 data points:", len(pts_2023))
    for c, v in pts_2023:
        print(f"  {c}: {v}%")
    return pts_2023,


@app.cell
def _(json, pts_2023):
    selected = ['Hong Kong SAR, China','Iran, Islamic Rep.','Canada','Japan','India','Korea, Rep.',
                'Australia','Chile','China','Indonesia','Israel','Germany','Brazil','Bahrain',
                'Greece','Austria','Ireland','Denmark','Finland','Italy','France','Jordan',
                'Kenya','Czechia','Bulgaria','Armenia']
    pts_dict = {c: v for c, v in pts_2023}
    bar_data = []
    for c in selected:
        if c in pts_dict:
            label = (c.replace('Hong Kong SAR, China','Hong Kong')
                      .replace('Iran, Islamic Rep.','Iran')
                      .replace('Korea, Rep.','South Korea'))
            bar_data.append({'n': label, 'v': pts_dict[c]})
    bar_data.sort(key=lambda x: x['v'])
    print(f"\nFinal count: {len(bar_data)}")
    print(json.dumps(bar_data, separators=(',', ':')))
    return bar_data,


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart sorted by value
        - **Year**: 2023 (most recent with broad coverage)
        - **Country selection**: 24 countries covering all continents and development levels
        - **Highlights**: Japan and India rival Canada; Germany and China surprisingly low;
          Iran elevated due to inflation hedging in equities; Hong Kong as extreme financial centre
        """
    )
    return


if __name__ == "__main__":
    app.run()
