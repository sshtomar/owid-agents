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
        # Coal Rents as Share of GDP — Methodology

        Documents the data pipeline behind viz-513: trend lines of coal rent revenue
        as a % of GDP for major coal-producing economies, 1990–2021.
        Note: Cabo Verde excluded due to anomalous data (sustained >15% despite no known coal industry).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NY-GDP-COAL-RT-ZS.json"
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
    real = [x for x in data if not any(kw.lower() in x['countryName'].lower() for kw in agg_keywords)
            and x['value'] is not None and x['countryName'] != 'Cabo Verde' and x['year'] >= 1990]
    print(f"Filtered points: {len(real)}")
    return (agg_keywords, real)


@app.cell
def _(real):
    from collections import defaultdict
    country_values = defaultdict(list)
    for x in real:
        country_values[x['countryName']].append(x['value'])
    avg = {c: sum(v) / len(v) for c, v in country_values.items() if len(v) > 5}
    top = sorted(avg.items(), key=lambda x: x[1], reverse=True)[:10]
    print("Top 10 coal rent countries (avg 1990-2021):")
    for c, v in top:
        print(f"  {c}: {v:.3f}%")
    return avg, country_values, defaultdict, top


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines showing annual coal rent %, 1990–2021
        - **Country selection**: Top 9 by average coal rent excluding Cabo Verde anomaly
        - **Key stories**: 2008 coal price spike visible in ALL countries simultaneously;
          China peaked at 5% in 2008, now below 1%; Czechia's rapid decline post-EU accession;
          Indonesia's growth as a major coal exporter
        """
    )
    return


@app.cell
def _(json, real):
    target = ['Kazakhstan', 'China', 'Indonesia', 'India', 'Australia',
              'Colombia', 'Bosnia and Herzegovina', 'Czechia', 'Botswana']
    by_country = {}
    for x in real:
        if x['countryName'] in target:
            by_country.setdefault(x['countryName'], []).append({'y': x['year'], 'v': round(x['value'], 4)})
    out = []
    for c in target:
        if c in by_country:
            pts = sorted(by_country[c], key=lambda x: x['y'])
            out.append({'n': c, 'pts': pts})
    print(json.dumps(out, separators=(",", ":")))
    return by_country, out, target


if __name__ == "__main__":
    app.run()
