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
        # Low-Birthweight Babies — Methodology

        Slope chart comparing 2000 vs 2020 low birthweight rates (%).
        Source: World Bank SH.STA.BRTW.ZS
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SH-STA-BRTW-ZS.json"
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
    val_2000 = {p['countryName']: round(p['value'], 1) for p in countries if p['year'] == 2000}
    val_2020 = {p['countryName']: round(p['value'], 1) for p in countries if p['year'] == 2020}
    val_2019 = {p['countryName']: round(p['value'], 1) for p in countries if p['year'] == 2019}
    val_recent = {}
    for cn, v in val_2020.items():
        val_recent[cn] = v
    for cn, v in val_2019.items():
        if cn not in val_recent:
            val_recent[cn] = v
    both = [(c, val_2000[c], val_recent[c]) for c in val_2000 if c in val_recent]
    both.sort(key=lambda x: x[1], reverse=True)
    print(f"Countries with 2000+recent data: {len(both)}")
    print(f"Value range 2000: {min(a for _,a,_ in both):.1f}% - {max(a for _,a,_ in both):.1f}%")
    return both, countries, val_2000, val_2019, val_2020, val_recent


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — shows change over 20 years across countries
        - **Country selection**: Top 15 by 2000 rate (South Asia and West Africa) + countries that got significantly worse
        - **Color**: By direction and magnitude of change
        - **Key story**: India dropped from 32.5% to 27.4% — progress, but still far too high;
          Jordan, South Korea, Dominican Republic increased despite development — likely driven by premature birth rises from ART and multiple pregnancies
        - **Reference**: WHO >10% rate = alert threshold
        """
    )
    return


@app.cell
def _(both, json):
    top15 = set(c for c, _, _ in both[:15])
    worsened = {c for c, a, b in both if b > a + 1.5}
    combined = top15 | worsened
    selected = [(c, a, b) for c, a, b in both if c in combined]
    selected.sort(key=lambda x: x[1], reverse=True)
    chart_data = [{'n': c.replace('Korea, Rep.', 'South Korea').replace('Cote d\'Ivoire', "Cote d'Ivoire").replace('Central African Republic', 'Cent. African Rep.'),
                   'a': a, 'b': b} for c, a, b in selected]
    print(json.dumps(chart_data, separators=(",", ":")))
    return chart_data, combined, selected, top15, worsened


if __name__ == "__main__":
    app.run()
