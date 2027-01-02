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
        # GDP per Capita PPP — Methodology

        Documents the data pipeline behind viz-511.

        Uses wb--NY-GDP-PCAP-PP-KD (GDP per capita, PPP, constant 2021 international $).
        12 countries selected to show diverse growth trajectories: fast risers (China, India,
        Bangladesh), stagnant (Japan, Brazil), high baseline (Ireland, Germany, Korea).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NY-GDP-PCAP-PP-KD.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    target = ['China', 'Korea, Rep.', 'India', 'Indonesia', 'Ireland',
              'Ethiopia', 'Bangladesh', 'Japan', 'Germany', 'Brazil',
              'Ghana', 'Iran, Islamic Rep.']
    by_country = {}
    for d in data:
        if d['value'] is not None and d['countryName'] in target and d['year'] >= 1990:
            by_country.setdefault(d['countryName'], {})[d['year']] = d['value']

    chart_data = []
    for c in target:
        if c not in by_country:
            continue
        pts = [{'y': yr, 'v': round(by_country[c][yr], 0)}
               for yr in sorted(by_country[c].keys())]
        chart_data.append({'n': c, 'pts': pts})

    print(f"Series: {len(chart_data)}")
    for s in chart_data:
        vs = [p['v'] for p in s['pts']]
        print(f"  {s['n']}: {s['pts'][0]['y']}-{s['pts'][-1]['y']}, ${min(vs):,.0f}-${max(vs):,.0f}")
    return chart_data, by_country, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines with log scale — log scale shows proportional growth
          so China's 14x growth is visually comparable to Ireland's 4x growth from a higher base
        - **Country selection**: 12 countries spanning all income levels and growth rates
        - **Time range**: 1990-2024 covers the post-cold-war growth period
        - **Highlights**: China's 14x growth is the standout; Ireland's 4x from high base is surprising
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
