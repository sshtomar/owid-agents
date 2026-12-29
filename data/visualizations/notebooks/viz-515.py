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
        # Youth Labor Force Participation — Methodology

        Documents the data pipeline behind viz-515: trend lines showing labor force
        participation rate for 15–24 year olds across diverse countries, 1990–2024.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SL-TLF-ACTI-1524-ZS.json"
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
            and x['value'] is not None]
    years = sorted(set(x['year'] for x in real))
    print(f"Country-level points: {len(real)}, years: {years[0]}-{years[-1]}")
    return agg_keywords, real, years


@app.cell
def _(real):
    target = ['Iceland', 'Denmark', 'Australia', 'Brazil', 'Ethiopia',
              'Germany', 'China', 'Bangladesh', 'Japan', 'India',
              'Indonesia', 'Korea, Rep.', 'Iran, Islamic Rep.']
    latest = {}
    for c in target:
        pts = sorted([x for x in real if x['countryName'] == c], key=lambda x: x['year'])
        if pts:
            latest[c] = pts[-1]['value']
            print(f"{c}: 1990={[x for x in pts if x['year']==1990][0]['value']:.1f}%, 2024={pts[-1]['value']:.1f}%")
    return latest, pts, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines, 1990–2024
        - **Country selection**: 13 countries covering high (Iceland 82%, Australia 70%) to low
          (Iran 23%, Korea 26%) participation, and interesting trajectories
        - **Key stories**: China dropped from 78% to 50% as education expanded;
          Ethiopia was near-universal at 75% until a sharp recent decline;
          Korea and Iran have structurally low youth participation;
          Bangladesh rose after 2016 as garment industry youth employment increased
        """
    )
    return


@app.cell
def _(json, real, target):
    by_country = {}
    for x in real:
        if x['countryName'] in target:
            by_country.setdefault(x['countryName'], []).append({'y': x['year'], 'v': round(x['value'], 1)})
    out = []
    for c in target:
        if c in by_country:
            pts = sorted(by_country[c], key=lambda x: x['y'])
            sampled = [p for p in pts if (p['y'] - pts[0]['y']) % 2 == 0 or p['y'] == pts[-1]['y']]
            out.append({'n': c, 'pts': sampled})
    print(json.dumps(out, separators=(",", ":")))
    return by_country, out, pts


if __name__ == "__main__":
    app.run()
