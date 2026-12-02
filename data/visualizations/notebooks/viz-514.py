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
        # Current Health Expenditure (% of GDP) — Methodology

        This notebook documents the data pipeline behind viz-514.
        Slope chart: top 25 countries by 2021 value, comparing 2000 vs 2021.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-XPD-CHEX-GD-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    AGGREGATES = ['Africa','Asia','Pacific','Europe','Caribbean','North America',
      'OECD','World','income','demographic','Euro area','IBRD','IDA','small states',
      'Arab','Latin America','South Asia','Sub-Saharan','Middle East','Fragility',
      'Heavily','Least developed','blend']
    def is_country(name):
        for agg in AGGREGATES:
            if agg.lower() in name.lower():
                return False
        return True
    pts = [p for p in data if p['value'] is not None and is_country(p['countryName'])]
    valmap = {}
    for p in pts:
        valmap.setdefault(p['countryName'],{})[p['year']] = p['value']
    slope = []
    for c, vm in valmap.items():
        if vm.get(2000) is not None and vm.get(2021) is not None:
            slope.append({'n': c, 'a': round(vm[2000], 1), 'b': round(vm[2021], 1)})
    slope.sort(key=lambda x: -x['b'])
    chart_data = slope[:25]
    import json
    print(json.dumps(chart_data))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
