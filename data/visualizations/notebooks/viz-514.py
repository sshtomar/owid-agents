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
        # Youth Labor Force Participation, 1990–2024 — Methodology

        Trend lines for 7 major world regions showing the decline in youth (15–24)
        labor force participation since 1990.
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
    region_map = {
        'Sub-Saharan Africa': 'Sub-Saharan Africa',
        'South Asia': 'South Asia',
        'East Asia & Pacific': 'East Asia & Pacific',
        'Europe & Central Asia': 'Europe & Central Asia',
        'Latin America & Caribbean': 'Latin America & Caribbean',
        'Middle East, North Africa, Afghanistan & Pakistan': 'Middle East & N. Africa',
        'High income': 'High Income',
    }

    regions = {}
    for r in data:
        cn = r['countryName']
        if cn in region_map:
            rn = region_map[cn]
            if rn not in regions:
                regions[rn] = []
            regions[rn].append({'y': r['year'], 'v': round(r['value'], 1)})

    result = []
    for rn, pts in regions.items():
        pts.sort(key=lambda x: x['y'])
        sampled = [p for p in pts if 1990 <= p['y'] <= 2024 and p['y'] % 2 == 0]
        result.append({'n': rn, 'pts': sampled})
        first, last = sampled[0], sampled[-1]
        print(f"{rn}: {first['v']}% ({first['y']}) → {last['v']}% ({last['y']}), change: {last['v']-first['v']:+.1f} pp")

    return regions, result, region_map


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows temporal evolution across multiple entities
        - **Region selection**: 7 major World Bank regional aggregates
        - **Time range**: 1990–2024, every 2 years
        - **Color**: Distinct palette from warm (high values) to cool (low values)
        - **Highlights**: East Asia fell from 70% to 47% — biggest decline; Middle East consistently lowest
        - **Interactivity**: Hover to isolate region and see exact year values
        """
    )
    return


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
