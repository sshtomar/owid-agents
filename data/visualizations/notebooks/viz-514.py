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
        # Anaemia in Pregnant Women — Methodology

        Documents the data pipeline behind viz-514: bar chart showing
        anaemia prevalence among pregnant women (aged 15–49).
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NUTRITION_ANAEMIA_PREGNANT_PREV.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    # ISO3 to full country name lookup (WHO GHO uses ISO3 codes as country names)
    iso3_names = {
        'AFG': 'Afghanistan', 'AGO': 'Angola', 'ARM': 'Armenia', 'AUS': 'Australia',
        'AZE': 'Azerbaijan', 'BGD': 'Bangladesh', 'BEN': 'Benin', 'BTN': 'Bhutan',
        'BOL': 'Bolivia', 'BFA': 'Burkina Faso', 'BDI': 'Burundi', 'CMR': 'Cameroon',
        'CAF': 'C. African Rep.', 'TCD': 'Chad', 'CIV': "Cote d'Ivoire", 'COD': 'DR Congo',
        'COG': 'Congo', 'ETH': 'Ethiopia', 'GAB': 'Gabon', 'GMB': 'Gambia',
        'GHA': 'Ghana', 'GIN': 'Guinea', 'GNB': 'Guinea-Bissau', 'IDN': 'Indonesia',
        'IND': 'India', 'LAO': 'Laos', 'LBR': 'Liberia', 'MDG': 'Madagascar',
        'MWI': 'Malawi', 'MDV': 'Maldives', 'MLI': 'Mali', 'MRT': 'Mauritania',
        'MOZ': 'Mozambique', 'MMR': 'Myanmar', 'NAM': 'Namibia', 'NPL': 'Nepal',
        'NER': 'Niger', 'NGA': 'Nigeria', 'PAK': 'Pakistan', 'PNG': 'Papua New Guinea',
        'RWA': 'Rwanda', 'SEN': 'Senegal', 'SLE': 'Sierra Leone', 'SOM': 'Somalia',
        'ZAF': 'South Africa', 'SSD': 'South Sudan', 'SDN': 'Sudan', 'TZA': 'Tanzania',
        'TLS': 'Timor-Leste', 'TGO': 'Togo', 'TON': 'Tonga', 'UGA': 'Uganda',
        'UZB': 'Uzbekistan', 'YEM': 'Yemen', 'ZMB': 'Zambia', 'ZWE': 'Zimbabwe',
        'ERI': 'Eritrea',
    }

    # Get latest value per country (real ISO3 codes only)
    latest = {}
    for x in data:
        code = x['country']
        if len(code) == 3 and code.isupper() and code in iso3_names:
            if x['value'] is not None:
                if code not in latest or x['year'] > latest[code]['year']:
                    latest[code] = x

    result = [{'n': iso3_names[code], 'v': round(d['value'], 1), 'yr': d['year']}
              for code, d in latest.items()]
    result.sort(key=lambda x: x['v'], reverse=True)
    print(f"Countries: {len(result)}")
    for r in result[:25]:
        print(f"  {r['n']}: {r['v']}% ({r['yr']})")
    return iso3_names, latest, result


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — clear ranking comparison
        - **Country selection**: Top 25 countries by anaemia prevalence
        - **Data notes**: WHO GHO uses ISO3 codes; lookup table maps to full names.
          Numeric codes (WHO regional aggregates) are excluded.
        - **Threshold**: WHO classifies ≥40% prevalence as a severe public health problem
        - **Color encoding**: Sequential warm palette; ≥40% highlighted in deep red
        - **Key insight**: The burden is concentrated in Sub-Saharan Africa and parts of South/SE Asia.
          Mali leads at 59%. Many countries exceed the WHO severe threshold of 40%.
        """
    )
    return


@app.cell
def _(json, result):
    chart_data = result[:25]
    print(json.dumps(chart_data, separators=(',', ':')))
    return (chart_data,)


if __name__ == "__main__":
    app.run()
