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
        # Education Spending Per Student: Relative Effort — Methodology

        Horizontal bar chart of government expenditure per primary school pupil
        as a percentage of GDP per capita, most recent year available (2010–2018).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-XPD-PRIM-PC-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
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

    latest = {}
    for r in data:
        if r['year'] >= 2010 and r['value'] is not None and r['value'] > 0:
            cn = r['countryName']
            if is_country(cn):
                if cn not in latest or r['year'] > latest[cn]['year']:
                    latest[cn] = r

    sorted_items = sorted(latest.items(), key=lambda x: -x[1]['value'])
    print(f"Countries with data (2010+): {len(sorted_items)}")
    print(f"Value range: {sorted_items[-1][1]['value']:.1f}% to {sorted_items[0][1]['value']:.1f}%")
    return latest, sorted_items


@app.cell
def _(sorted_items):
    # Top 20 high spenders + 7 lowest (excluding extreme outlier Kazakhstan=0.2)
    top20 = sorted_items[:20]
    bot = [(cn, v) for cn, v in sorted_items if v['value'] >= 1.0][-7:]

    combined = [(cn, v) for cn, v in top20] + bot
    print(f"Selected {len(combined)} countries for chart")
    for cn, v in combined[:5]:
        print(f"  {cn}: {v['value']:.1f}% ({v['year']})")
    return bot, combined, top20


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — good for comparing many labeled values
        - **Metric**: Relative spending (% of GDP per capita), not absolute dollar amounts
        - **Country selection**: Top 20 high spenders + 7 lowest spending countries for contrast
        - **Color**: Warm-to-cool gradient tied to value (highest = orange)
        - **Highlights**: Cuba spends 49% — extraordinary by any measure; several W. African countries under 7%
        """
    )
    return


@app.cell
def _(combined, json):
    chart_data = [{"n": cn, "v": round(v["value"], 1)} for cn, v in combined]
    print(json.dumps(chart_data, separators=(",", ":")))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
