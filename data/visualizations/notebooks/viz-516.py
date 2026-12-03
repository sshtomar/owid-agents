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
        # Women Surviving to 65: Six Decades of Gains — Methodology

        Trend lines for 8 countries, female survival to age 65 (% of cohort), 1960–2022.
        Shows China's recovery from famine lows and South Korea's dramatic climb.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SP-DYN-TO65-FE-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    targets = {'Japan', 'Korea, Rep.', 'Germany', 'Brazil', 'China', 'India', 'Ethiopia', 'Indonesia'}
    colors = {
        'Japan': '#EA5E33', 'Korea, Rep.': '#F29A44', 'Germany': '#8BAD72',
        'Brazil': '#5B9E78', 'China': '#C49A45', 'India': '#A6C4A2',
        'Ethiopia': '#B34B3B', 'Indonesia': '#7A786F'
    }

    countries = {}
    for d in data:
        if d['value'] is None: continue
        name = d['countryName']
        if name in targets:
            if name not in countries:
                countries[name] = {}
            countries[name][d['year']] = round(d['value'], 1)

    result = []
    for name in ['Japan', 'Korea, Rep.', 'Germany', 'Brazil', 'China', 'India', 'Ethiopia', 'Indonesia']:
        if name not in countries: continue
        yrs = countries[name]
        pts = [(y, yrs[y]) for y in range(1960, 2024, 2) if y in yrs]
        result.append({'n': name, 'pts': [{'y': y, 'v': v} for y, v in pts], 'c': colors[name]})
        last = pts[-1]
        print(f"{name}: {pts[0][0]}={pts[0][1]}% -> {last[0]}={last[1]}%")

    return (result,)


@app.cell
def _(json, result):
    print(json.dumps(result, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
