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
        # Cervical Cancer Screening Coverage — Methodology

        Horizontal bar chart showing the top 15 and bottom 15 countries by
        cervical cancer screening coverage (women aged 30–49), 2022.
        Illustrates the extreme preventable gap in cancer prevention.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NCD_CXCA_SCREENED_WITHIN_TIMEPERIOD.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    WHO_REGIONS = {'WB_UMI','AFR','AMR','EMR','EUR','SEAR','WPR','WB_HI','WB_LI','WB_LMI','GLB','GLOBAL'}
    real = [x for x in data if x['country'] not in WHO_REGIONS]
    from collections import defaultdict
    by_code = defaultdict(list)
    for row in real:
        if row['value'] is not None:
            by_code[row['country']].append(row['value'])
    country_vals = {c: max(v) for c, v in by_code.items() if v}
    vals_sorted = sorted(country_vals.items(), key=lambda x: -x[1])
    print(f"Countries: {len(vals_sorted)}")
    print(f"Value range: {vals_sorted[-1][1]:.0f}% - {vals_sorted[0][1]:.0f}%")
    return by_code, country_vals, real, vals_sorted, WHO_REGIONS


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — single cross-section (2022)
        - **Layout**: Two groups: top 15 and bottom 15 countries, separated by dashed divider
        - **Color**: Green for high-coverage (goal met), red for low-coverage (gap)
        - **Story**: 99% in Sweden vs 0% in Benin — same disease, vastly different prevention
        - **Data note**: WHO data has 4 entries per country; taking max (conservative estimate)
        """
    )
    return


@app.cell
def _(json, vals_sorted):
    ISO3_MAP = {
        'SWE':'Sweden','CZE':'Czech Rep.','CRI':'Costa Rica','SVN':'Slovenia',
        'BRB':'Barbados','COL':'Colombia','TKM':'Turkmenistan','FIN':'Finland',
        'HRV':'Croatia','HUN':'Hungary','NZL':'New Zealand','SLV':'El Salvador',
        'BMU':'Bermuda','POL':'Poland','PRT':'Portugal','AUS':'Australia',
        'AUT':'Austria','DEU':'Germany','GRC':'Greece','SMR':'San Marino',
        'LAO':'Laos','CMR':'Cameroon','MLI':'Mali','TCD':'Chad','TON':'Tonga',
        'SYR':'Syria','LBY':'Libya','MMR':'Myanmar','NER':'Niger','TGO':'Togo',
        'LBR':'Liberia','MDG':'Madagascar','SOM':'Somalia','EGY':'Egypt',
        'IND':'India','PAK':'Pakistan','SDN':'Sudan','TLS':'Timor-Leste',
        'BEN':'Benin','MRT':'Mauritania'
    }
    named = [(ISO3_MAP.get(c, c), int(v)) for c, v in vals_sorted]
    named_known = [(n, v) for n, v in named if len(n) > 3]
    top15 = named_known[:15]
    bottom15 = named_known[-15:]
    print("TOP 15:", json.dumps(top15))
    print("BOTTOM 15:", json.dumps(bottom15))
    return ISO3_MAP, bottom15, named, named_known, top15


if __name__ == "__main__":
    app.run()
