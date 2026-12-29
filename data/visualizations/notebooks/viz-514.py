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
        # Net Energy Imports — Methodology

        Documents the data pipeline behind viz-514: diverging bar chart showing
        net energy imports as % of energy use in 2022.
        Positive = imports, Negative = exports.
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
    agg_keywords = ['World', 'Africa', 'Asia', 'Europe', 'OECD', 'income', 'dividend', 'Arab', 'Euro',
                    'Caribbean', 'Pacific', 'Latin', 'Sub-Saharan', 'East Asia', 'Middle East',
                    'North America', 'Fragile', 'IDA', 'IBRD', 'Heavily', 'Least', 'Small',
                    'states', 'development', 'South Asia', 'FCV', 'Conflict']
    real = [x for x in data if not any(kw.lower() in x['countryName'].lower() for kw in agg_keywords)
            and x['value'] is not None]
    v2022 = {x['countryName']: round(x['value'], 1) for x in real if x['year'] == 2022}
    print(f"Countries in 2022: {len(v2022)}")
    return agg_keywords, real, v2022


@app.cell
def _(v2022):
    importers = sorted([(v, c) for c, v in v2022.items() if v > 60], reverse=True)[:10]
    exporters = sorted([(v, c) for c, v in v2022.items() if v < -50 and v > -400])[:8]
    print("Top importers:")
    for v, c in importers:
        print(f"  {c}: {v}%")
    print("Top exporters:")
    for v, c in exporters:
        print(f"  {c}: {v}%")
    return exporters, importers


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Diverging horizontal bar chart (zero = energy neutral)
        - **Year**: 2022 (latest available with broad coverage)
        - **Excluded**: Extreme outliers with values < -400% (Congo Rep., Gabon 1995)
        - **Key stories**: Hong Kong imports 176% of what it uses (re-exports energy);
          Angola exports 360% of its domestic consumption; island nations highly dependent;
          Iraq and Azerbaijan shifted from near-zero to major exporters as oil/gas infrastructure grew
        """
    )
    return


@app.cell
def _(exporters, importers, json, v2022):
    all_sel = [(c, v2022[c]) for c in [x[1] for x in importers]] + [(c, v2022[c]) for c in [x[1] for x in exporters]]
    all_sel.sort(key=lambda x: x[1])
    chart_data = [{'n': c, 'v': v} for c, v in all_sel]
    print(json.dumps(chart_data, separators=(",", ":")))
    return all_sel, chart_data


if __name__ == "__main__":
    app.run()
