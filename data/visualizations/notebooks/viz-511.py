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
        # GDP per Capita PPP (1990–2024) — Methodology

        Documents the data pipeline behind viz-511: trend lines showing
        purchasing-power-adjusted income growth across 10 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--NY-GDP-PCAP-PP-KD.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    pts = [p for p in data if p["value"] is not None and len(p["country"]) == 2]
    agg = ["income","region","dividend","world","africa","asia","europe","america","caribbean","pacific","baltics","central","euro","oecd","ida","ibrd","post-","early-","late-","pre-","heavily"]
    individual = [p for p in pts if not any(a in p["countryName"].lower() for a in agg)]
    countries = {}
    for p in individual:
        if p["countryName"] not in countries:
            countries[p["countryName"]] = {}
        countries[p["countryName"]][p["year"]] = p["value"]
    print(f"Individual countries: {len(countries)}")
    return countries, individual, pts


@app.cell
def _(countries):
    target = ["China","India","Korea, Rep.","Bangladesh","Germany","Japan","Brazil","Ethiopia","Indonesia","Egypt, Arab Rep."]
    names_map = {"Korea, Rep.": "South Korea", "Egypt, Arab Rep.": "Egypt"}
    chart_data = []
    for c in target:
        if c in countries:
            cdata = countries[c]
            series = [round(cdata[y], 0) for y in range(1990, 2025) if y in cdata]
            n = names_map.get(c, c)
            if series:
                chart_data.append({"n": n, "s": series, "y0": 1990})
                y0, y1 = series[0], series[-1]
                print(f"{n}: {y0:.0f} -> {y1:.0f} ({(y1/y0-1)*100:.0f}% growth)")
    return chart_data, names_map, target


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Trend lines — shows continuous trajectory, not just endpoints
        - **Country selection**: China (fastest growth), India/Bangladesh/Indonesia (emerging Asia),
          South Korea (already-developed Asia), Germany/Japan (slow-growth rich nations),
          Brazil/Egypt/Ethiopia (diverse comparison)
        - **PPP vs nominal**: PPP allows fair comparison of real living standards across countries
        - **Story**: Asian economies compressed decades of catch-up; China's 14x growth is the headline
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
