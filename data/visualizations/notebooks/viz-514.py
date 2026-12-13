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
        # Universal Primary Education Progress — Methodology

        Slope chart showing primary school adjusted net enrollment rates from earliest
        available (mostly mid-1980s) to latest available (mostly 2015–2019).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-TENR.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    agg_kw = ["World","Africa","Asia","Europe","Americas","Pacific","Arab","Caribbean","income",
              "dividend","OECD","IBRD","IDA","HIPC","states","Central Asia","South Asia",
              "East Asia","Latin","Middle East","North Africa","Sub-Saharan","Central Europe",
              "Fragility","Union","countries","Baltics","Saharan","Developed"]
    real = [p for p in data if p["value"] is not None and
            not any(k.lower() in p["countryName"].lower() for k in agg_kw)]
    from collections import defaultdict
    by_c = defaultdict(list)
    for p in real:
        by_c[p["countryName"]].append(p)
    print(f"Countries: {len(by_c)}")
    return by_c, defaultdict, real


@app.cell
def _(by_c, json):
    selections = []
    for name, rows in by_c.items():
        rows.sort(key=lambda x: x["year"])
        early = [r for r in rows if 1985 <= r["year"] <= 1993]
        late = [r for r in rows if 2010 <= r["year"] <= 2019]
        if early and late:
            a = early[0]
            b = late[-1]
            if a["value"] < 85:
                selections.append({"n": name, "a": round(a["value"], 1), "ya": a["year"],
                                   "b": round(b["value"], 1), "yb": b["year"]})
    selections.sort(key=lambda x: x["b"] - x["a"], reverse=True)
    print(f"Countries: {len(selections)}")
    for d in selections[:8]:
        print(f"  {d['n']}: {d['a']}% ({d['ya']}) → {d['b']}% ({d['yb']})")
    print(json.dumps(selections, separators=(",", ":")))
    return (selections,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — directly shows the magnitude of progress per country
        - **Country selection**: Countries starting below 85% with meaningful improvement;
          focused on sub-Saharan Africa plus Bangladesh, India, Colombia, Algeria, Iran
        - **Year ranges**: Intentionally mixed (earliest vs latest available) rather than
          forcing a single year — this better captures each country's true trajectory
        - **Color**: by absolute percentage point gain — darker green = more improvement
        - **Reference line**: 90% threshold marks "near-universal" access
        - **Story**: Ethiopia from 29% to 85%; Burkina Faso from 22% to 79%; Algeria
          and Iran near 100%; most sub-Saharan African countries crossed 70%+ by 2018
        """
    )
    return


if __name__ == "__main__":
    app.run()
