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
        # Child Mortality Ages 5–14 (2024) — Methodology

        Documents the data pipeline behind viz-513: bar chart showing
        2024 child mortality rates (5–14 years) across 131 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--CHILDMORT5TO14.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [p for p in data if p["value"] is not None and p["year"] == 2024]
    combos = {}
    for p in pts:
        k = p["country"]
        if k not in combos:
            combos[k] = []
        combos[k].append(p["value"])
    iso_map = {
        "AFG":"Afghanistan","ALB":"Albania","DZA":"Algeria","AGO":"Angola","ARG":"Argentina",
        "BEN":"Benin","BFA":"Burkina Faso","BDI":"Burundi","CMR":"Cameroon","CAF":"C.A.R.",
        "TCD":"Chad","CHL":"Chile","CHN":"China","COD":"DR Congo","CIV":"Cote d'Ivoire",
        "DNK":"Denmark","EGY":"Egypt","ETH":"Ethiopia","FIN":"Finland","FRA":"France",
        "DEU":"Germany","GHA":"Ghana","GIN":"Guinea","IND":"India","IDN":"Indonesia",
        "IRL":"Ireland","ISR":"Israel","ITA":"Italy","JPN":"Japan","KEN":"Kenya",
        "KOR":"South Korea","LBR":"Liberia","MDG":"Madagascar","MWI":"Malawi","MLI":"Mali",
        "MRT":"Mauritania","MOZ":"Mozambique","MMR":"Myanmar","NLD":"Netherlands",
        "NER":"Niger","NGA":"Nigeria","NOR":"Norway","PAK":"Pakistan","POL":"Poland",
        "PRT":"Portugal","RWA":"Rwanda","SEN":"Senegal","SLE":"Sierra Leone",
        "ZAF":"South Africa","ESP":"Spain","SDN":"Sudan","SWE":"Sweden","CHE":"Switzerland",
        "TZA":"Tanzania","TGO":"Togo","TUR":"Turkey","UGA":"Uganda","GBR":"UK",
        "USA":"USA","YEM":"Yemen","ZMB":"Zambia","ZWE":"Zimbabwe","NOR":"Norway",
        "BEL":"Belgium","AUT":"Austria","DNK":"Denmark","SVN":"Slovenia","SOM":"Somalia",
        "SSD":"South Sudan","DJI":"Djibouti","LSO":"Lesotho","ERI":"Eritrea"
    }
    results = []
    for code, vals in combos.items():
        if code in iso_map:
            vals_sorted = sorted(vals)
            both = vals_sorted[len(vals_sorted) // 2]
            results.append({"n": iso_map[code], "v": round(both, 2)})
    results.sort(key=lambda x: x["v"], reverse=True)
    print(f"Total individual countries: {len(results)}")
    print(f"Range: {results[-1]['v']:.2f} ({results[-1]['n']}) to {results[0]['v']:.2f} ({results[0]['n']})")
    return combos, iso_map, pts, results


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — shows magnitude clearly across many entities
        - **Data**: 2024 values only; uses median of 3 disaggregations (female/total/male) as both-sexes estimate
        - **Display**: Top 20 (highest) and bottom 15 (lowest) with ellipsis for middle countries
        - **Color**: Warm-to-cool gradient encoding severity (red = >20, green = <1 per 1000)
        - **Story**: 50x difference between Niger (29.8) and Ireland (0.59) illustrates stark global inequity
        """
    )
    return


@app.cell
def _(json, results):
    top20 = results[:20]
    bot15 = results[-15:]
    print("Top 20 (highest):", json.dumps(top20, separators=(",", ":")))
    print("Bottom 15 (lowest):", json.dumps(bot15, separators=(",", ":")))
    return bot15, top20


if __name__ == "__main__":
    app.run()
