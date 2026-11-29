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
        # Overweight Prevalence Among Adults -- Methodology

        Documents the data pipeline for viz-513: a slope chart comparing
        overweight prevalence (BMI >= 25) in 1980 vs. 2024 across 26 countries.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NCD_BMI_25A.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # Multiple entries per country/year (sex-disaggregated); take average across all entries
    from collections import defaultdict
    cy = defaultdict(list)
    for p in data:
        cy[(p['country'], p['year'])].append(p['value'])
    combined = {k: sum(v) / len(v) for k, v in cy.items()}

    # ISO code to full name mapping for countries in this dataset
    iso_names = {
        'ASM': 'American Samoa', 'BHS': 'Bahamas', 'BLZ': 'Belize',
        'ARG': 'Argentina', 'ARE': 'UAE', 'BHR': 'Bahrain',
        'BOL': 'Bolivia', 'BRA': 'Brazil', 'AUS': 'Australia',
        'ATG': 'Antigua & Barbuda', 'BMU': 'Bermuda', 'AZE': 'Azerbaijan',
        'ALB': 'Albania', 'BIH': 'Bosnia & Herz.', 'ARM': 'Armenia',
        'BLR': 'Belarus', 'BEL': 'Belgium', 'BGR': 'Bulgaria',
        'AFG': 'Afghanistan', 'AND': 'Andorra', 'AUT': 'Austria',
        'AGO': 'Angola', 'BEN': 'Benin', 'BGD': 'Bangladesh',
        'BFA': 'Burkina Faso', 'BDI': 'Burundi'
    }

    # Countries with both 1980 and 2024
    regions = set('GLOBAL AFR AMR EMR EUR SEAR WPR'.split())
    all_c = set(c for (c, y) in combined if c not in regions)
    c1980 = {c: combined[(c, 1980)] for c in all_c if (c, 1980) in combined}
    c2024 = {c: combined[(c, 2024)] for c in all_c if (c, 2024) in combined}
    both = {c for c in c1980 if c in c2024}
    print(f'Countries with both 1980 and 2024: {len(both)}')

    chart_data = []
    for c in both:
        name = iso_names.get(c, c)
        a = round(c1980[c], 1)
        b = round(c2024[c], 1)
        chart_data.append({'n': name, 'a': a, 'b': b})

    chart_data.sort(key=lambda x: -x['b'])
    for item in chart_data:
        print(f"  {item['n']}: {item['a']}% -> {item['b']}% (+{item['b']-item['a']:.1f}%)")
    return chart_data, combined, iso_names


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — dramatic visual of rise from 1980 to 2024
        - **Country selection**: All 26 countries available in both endpoints of this dataset
        - **Color**: By magnitude of increase — warmest for biggest jumps
        - **Highlights**: American Samoa 81.6% -> 91%; Afghanistan 5.7% -> 51% (unexpected)
        """
    )
    return


@app.cell
def _(chart_data, json):
    print(json.dumps(chart_data, separators=(',', ':')))
    return


if __name__ == "__main__":
    app.run()
