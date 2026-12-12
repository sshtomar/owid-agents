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
        # Lifetime Risk of Maternal Death: 1985 vs 2023 -- Methodology

        Dataset: wb--SH-MMR-RISK-ZS (World Bank, Lifetime risk of maternal death %)
        Shows the probability that a 15-year-old girl will eventually die from a maternal cause.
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
    agg = {'1A','1W','4E','7E','8S','B8','EU','F2','OE','S1','S2','S3','S4',
           'T2','T3','T4','T5','T6','T7','V1','V2','V3','V4','XC','XD','XE',
           'XF','XG','XH','XI','XJ','XL','XM','XN','XO','XP','XQ','XT','XU',
           'Z4','Z7','ZF','ZG','ZH','ZI','ZJ','ZQ','ZT'}
    real = [p for p in data if p["value"] is not None
            and p["country"] not in agg
            and p["country"].isalpha()
            and len(p["country"]) == 2]

    pts1985 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 1985}
    pts2023 = {p["country"]: (p["value"], p["countryName"]) for p in real if p["year"] == 2023}
    print(f"1985 countries: {len(pts1985)}, 2023 countries: {len(pts2023)}")
    return agg, pts1985, pts2023, real


@app.cell
def _(pts1985, pts2023):
    name_map = {
        "Congo, Dem. Rep.": "DR Congo",
        "Cote d'Ivoire": "Cote d'Ivoire",
        "Gambia, The": "Gambia",
    }
    # Top 15 by 1985 value + 5 low-risk
    both = {}
    for code in pts1985:
        yr_b = pts2023.get(code)
        if yr_b:
            a, name = pts1985[code]
            b = yr_b[0]
            name = name_map.get(name, name)
            both[code] = {"n": name, "a": round(a, 3), "b": round(b, 3)}

    sorted_by_start = sorted(both.items(), key=lambda x: x[1]["a"], reverse=True)
    top15 = [c for c, _ in sorted_by_start[:15]]
    low_risk = [c for c in ["JP", "DE", "AU", "FR", "IS"] if c in both]
    picks = list(dict.fromkeys(top15 + low_risk))
    chart_data = [both[c] for c in picks]
    print(f"Chart entries: {len(chart_data)}")
    for d in chart_data[:5]:
        pct = round((d["a"] - d["b"]) / d["a"] * 100) if d["a"] else 0
        print(f"  {d['n']}: {d['a']}% -> {d['b']}% ({pct}% drop)")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — dramatic before/after on a log-ish scale
        - **Country selection**: 15 highest-risk countries in 1985 + 5 low-risk (Japan, Germany, etc.)
          for stark contrast
        - **Time range**: 1985 vs 2023 (nearly four decades of maternal health progress)
        - **Highlights**: Bangladesh 95% drop; Bhutan 99% drop; Chad still >4% in 2023 (1-in-24 risk);
          Japan/Germany below 0.01% (1-in-10,000 risk)
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
