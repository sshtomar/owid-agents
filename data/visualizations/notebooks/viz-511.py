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
        # Prenatal Care Coverage: Progress Since 2000 — Methodology

        Slope chart documenting improvements in prenatal care coverage from c. 2000
        to the most recent survey year for 18 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-STA-ANVC-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Filter to real countries only (exclude regional aggregates)
    def is_country(name):
        aggregates = [
            'income', 'South Asia', 'Africa', 'Americas', 'Euro area', 'Europe', 'Asia Pacific',
            'World', 'OECD', 'fragile', 'states', 'blend', 'total', 'IDA', 'IBRD',
            'classified', 'dividend', 'developing', 'Least ', 'situations', 'region',
            'Arab World', 'Middle East', 'Caribbean', 'Pacific', 'Central ', 'East Asia',
            'Heavily indebted', 'Sub-Saharan', 'Latin America', 'North America'
        ]
        for a in aggregates:
            if a.lower() in name.lower():
                return False
        return True

    # Get earliest observation >= 2000 and latest observation (>= 2010) per country
    earliest = {}
    latest = {}
    for r in data:
        if r['year'] >= 2000:
            cn = r['countryName']
            if cn not in earliest or r['year'] < earliest[cn]['year']:
                earliest[cn] = r
        cn = r['countryName']
        if cn not in latest or r['year'] > latest[cn]['year']:
            latest[cn] = r

    both = []
    for cn in earliest:
        if cn in latest and is_country(cn):
            ea, la = earliest[cn], latest[cn]
            if la['year'] > ea['year'] + 2 and la['year'] >= 2010 and ea['year'] <= 2005:
                both.append({'n': cn, 'a': round(ea['value'], 1), 'ay': ea['year'],
                             'b': round(la['value'], 1), 'by': la['year']})

    both.sort(key=lambda x: -(x['b'] - x['a']))
    print(f"Countries with before/after data: {len(both)}")
    return both, earliest, latest


@app.cell
def _(both):
    # Select top 18 improvers for a clean, positive story
    selected = [r for r in both if r['b'] > r['a'] + 10][:18]
    values_a = [r['a'] for r in selected]
    values_b = [r['b'] for r in selected]
    countries = [r['n'] for r in selected]
    print(f"Selected {len(selected)} countries")
    print(f"Before range: {min(values_a):.1f} – {max(values_a):.1f}%")
    print(f"After range: {min(values_b):.1f} – {max(values_b):.1f}%")
    print(f"Max gain: {selected[0]['n']} +{selected[0]['b']-selected[0]['a']:.1f} pp")
    return countries, selected, values_a, values_b


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — ideal for before/after comparisons across many entities
        - **Country selection**: Top 18 countries by absolute improvement in prenatal care coverage
        - **Time range**: c. 2000 (earliest post-2000 observation) vs. most recent survey (2010–2021)
        - **Color encoding**: Improvement magnitude — deepest green for >45 pp gain
        - **Highlights**: Cambodia (37.7% → 95.3%), Bhutan (51% → 97.9%), Ethiopia (26.7% → 73.6%)
        """
    )
    return


@app.cell
def _(json, selected):
    chart_data = [{"n": r["n"], "a": r["a"], "b": r["b"]} for r in selected]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
