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
        # Lifetime Risk of Maternal Death — Methodology

        Slope chart comparing 1990 vs 2020 lifetime maternal death risk (%).
        Source: World Bank SH.MMR.RISK.ZS
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-MMR-RISK-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_codes = {'ZH','ZI','1A','S3','B8','V2','Z4','4E','T4','XC','Z7','7E','T7','EU','F2','XE','XD','XF',
                 'ZT','XH','XI','XG','V3','ZJ','XJ','T2','XL','XO','XM','XN','ZQ','XQ','T3','XP','XU',
                 'OE','S4','S2','V4','V1','S1','8S','T5','ZG','ZF','T6','XT','1W'}
    countries = [p for p in data if p['country'] not in agg_codes and p['value'] is not None]
    val_1990 = {p['countryName']: round(p['value'], 2) for p in countries if p['year'] == 1990}
    val_2020 = {p['countryName']: round(p['value'], 2) for p in countries if p['year'] == 2020}
    both = [(c, val_1990[c], val_2020[c]) for c in val_1990 if c in val_2020]
    both.sort(key=lambda x: x[1], reverse=True)
    print(f"Countries with both 1990 and 2020 data: {len(both)}")
    print(f"Value range 1990: {min(a for _,a,_ in both):.2f}% - {max(a for _,a,_ in both):.2f}%")
    print(f"Value range 2020: {min(b for _,_,b in both):.2f}% - {max(b for _,_,b in both):.2f}%")
    return both, countries, val_1990, val_2020


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — ideal for showing change between two time points across many entities
        - **Country selection**: Top 15 by 1990 risk + 5 medium-risk countries with large absolute changes
        - **Time range**: 1990–2020 (30 years, good before/after framing)
        - **Color**: By magnitude of change (deep green = exceptional improvement, red = got worse)
        - **Key story**: CAR got worse (+2.42pp); Afghanistan, Ethiopia, Bangladesh made dramatic progress
        """
    )
    return


@app.cell
def _(both, json):
    selected_names = {c for c, _, _ in both[:15]}
    medium = [(c, a, b) for c, a, b in both[15:] if a >= 1.5]
    medium.sort(key=lambda x: abs(x[2]-x[1]), reverse=True)
    for c, a, b in medium[:5]:
        selected_names.add(c)
    chart_data = [{"n": c, "a": a, "b": b} for c, a, b in both if c in selected_names]
    chart_data.sort(key=lambda x: x["a"], reverse=True)
    print(json.dumps(chart_data, separators=(",", ":")))
    return chart_data, medium, selected_names


if __name__ == "__main__":
    app.run()
