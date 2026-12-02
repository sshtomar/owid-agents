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
        # R&D Expenditure (% of GDP) — Methodology

        This notebook documents the data pipeline behind viz-511.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--GB-XPD-RSDV-GD-ZS.json"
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
    print(f"Individual country points: {len(pts)}")
    return (pts,)


@app.cell
def _(pts):
    top10 = ['Israel','Korea, Rep.','Japan','Belgium','Austria','Germany','Finland','Denmark','China']
    valmap = {}
    for p in pts:
        valmap.setdefault(p['countryName'],{})[p['year']] = p['value']
    chart_data = []
    for c in top10:
        if c not in valmap:
            continue
        vm = valmap[c]
        series = [{'y': y, 'v': round(vm[y], 2)} for y in sorted([yr for yr in vm if 2000 <= yr <= 2022])]
        label = 'Korea' if c == 'Korea, Rep.' else c
        chart_data.append({'n': label, 'pts': series})
    import json
    print(json.dumps(chart_data))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
