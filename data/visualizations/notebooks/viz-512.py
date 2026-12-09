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
        # Persistence to Last Grade of Primary School -- Methodology

        Slope chart comparing the share of students who persist to the
        last grade of primary school between ~1985-1995 and ~2015-2023.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--SE-PRM-PRSL-ZS.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    aggregate_keywords = ['World', 'income', 'dividend', 'region', 'area', 'countries',
                          'Europe', 'Asia', 'Africa', 'Latin', 'Middle', 'America',
                          'Pacific', 'South', 'Caribbean', 'OECD', 'IBRD', 'IDA',
                          'Euro', 'Baltics', 'Central', 'Other', 'small states', 'states']
    countries_data = {}
    for p in data:
        name = p['countryName']
        if p['value'] is not None and not any(kw.lower() in name.lower() for kw in aggregate_keywords):
            if name not in countries_data:
                countries_data[name] = []
            countries_data[name].append({'year': p['year'], 'value': round(p['value'], 1)})
    print(f"Individual countries: {len(countries_data)}")
    return (countries_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart -- comparing two time points reveals direction and magnitude of change
        - **Early period**: ~1985-1995 (most available data)
        - **Late period**: 2015-2023 (most recent)
        - **Country selection**: 17 countries spanning full outcome range including improvers,
          decliners, and stable high/low performers
        - **Color**: By change direction and magnitude -- diverging scheme
        - **Highlights**: Guatemala improved 51 percentage points; Burkina Faso dropped 43 pp;
          India improved 21 pp; European countries plateaued near 99%
        """
    )
    return


@app.cell
def _(json, countries_data):
    selected_names = [
        'Burkina Faso', 'Burundi', 'Ethiopia', 'Cameroon', 'Bangladesh',
        'Chad', 'Congo, Dem. Rep.', 'India', 'Cambodia',
        'Brazil', 'Guatemala', 'France', 'Hungary', 'Finland',
        'Chile', 'Egypt, Arab Rep.', 'Bulgaria'
    ]
    chart_data = []
    for name in selected_names:
        if name in countries_data:
            pts = sorted(countries_data[name], key=lambda x: x['year'])
            early = [p for p in pts if 1985 <= p['year'] <= 1995]
            late = [p for p in pts if p['year'] >= 2015]
            if not early:
                early = [pts[0]]
            if not late:
                late = [pts[-1]]
            chart_data.append({
                'n': name,
                'a': early[0]['value'],
                'b': late[-1]['value']
            })
    chart_data.sort(key=lambda x: x['b'])
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
