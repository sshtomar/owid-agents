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
        # Mobile Cellular Subscriptions — Methodology

        This notebook documents the data pipeline behind viz-513.
        Sparkline grid: 13 countries, 1995-2023.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--IT-CEL-SETS-P2.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    AGGREGATES = ['Africa','Asia','Pacific','Europe','Caribbean','North America',
      'OECD','World','income','demographic','Euro area','IBRD','IDA','small states',
      'Arab','Latin America','South Asia','Sub-Saharan','Middle East','Fragility']
    def is_country(name):
        for agg in AGGREGATES:
            if agg.lower() in name.lower():
                return False
        return True
    pts = [p for p in data if p['value'] is not None and is_country(p['countryName'])]
    valmap = {}
    for p in pts:
        valmap.setdefault(p['countryName'],{})[p['year']] = p['value']
    story = ['China','India','Brazil','Germany','Kenya','Indonesia','Japan',
             'Korea, Rep.','Bangladesh','Ethiopia','France','Ghana','Iran, Islamic Rep.']
    result = []
    for c in story:
        if c not in valmap:
            continue
        vm = valmap[c]
        series = [round(vm.get(y) or 0, 1) for y in range(1995, 2024)]
        label = 'Korea' if c == 'Korea, Rep.' else ('Iran' if c == 'Iran, Islamic Rep.' else c)
        result.append({'n': label, 's': series, 'e': series[0], 'l': series[-1], 'y0': 1995})
    import json
    print(json.dumps(result))
    return (result,)


if __name__ == "__main__":
    app.run()
