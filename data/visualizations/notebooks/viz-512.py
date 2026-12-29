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
        # Mega-City Population Share — Methodology

        Documents the data pipeline behind viz-512: trend lines showing the share
        of population living in cities over 1 million people, 1960–2024.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-URB-MCTY-TL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_keywords = ['World', 'Africa', 'Asia', 'Europe', 'OECD', 'income', 'dividend', 'Arab', 'Euro',
                    'Caribbean', 'Pacific', 'Latin', 'Sub-Saharan', 'East Asia', 'Middle East',
                    'North America', 'Fragile', 'IDA', 'IBRD', 'Heavily', 'Least', 'Small',
                    'states', 'development', 'South Asia', 'FCV', 'Conflict']
    real = [x for x in data if not any(kw.lower() in x['countryName'].lower() for kw in agg_keywords) and x['value'] is not None]
    print(f"Country-level points: {len(real)}")
    return (agg_keywords, real)


@app.cell
def _(real):
    target = ['Japan', 'China', 'Brazil', 'Korea, Rep.', 'Australia',
              'Colombia', 'Argentina', 'India', 'Germany', 'France']
    by_country = {}
    for x in real:
        if x['countryName'] in target:
            by_country.setdefault(x['countryName'], []).append({'y': x['year'], 'v': round(x['value'], 1)})
    for c in target:
        if c in by_country:
            pts = sorted(by_country[c], key=lambda x: x['y'])
            print(f"{c}: {pts[0]['y']}-{pts[-1]['y']}, latest={pts[-1]['v']}%")
    return by_country, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines (time series), 1960–2024
        - **Country selection**: 10 major economies with long time series
        - **Key stories**: China's explosive mega-city growth post-1990; Japan stable at 65%;
          India and Germany remain below 20% (dispersed urban structure)
        - **Data sampled**: Every 2 years to reduce file size
        """
    )
    return


@app.cell
def _(by_country, json, target):
    out = []
    for c in target:
        if c in by_country:
            pts = sorted(by_country[c], key=lambda x: x['y'])
            sampled = [p for p in pts if (p['y'] - pts[0]['y']) % 4 == 0]
            if pts[-1] not in sampled:
                sampled.append(pts[-1])
            out.append({'n': c, 'pts': sampled})
    print(json.dumps(out, separators=(",", ":")))
    return (out,)


if __name__ == "__main__":
    app.run()
