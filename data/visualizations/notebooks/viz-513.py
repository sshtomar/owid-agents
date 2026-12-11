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
        # Hypertension Prevalence — Methodology

        Slope chart comparing early-1990s vs 2015-2019 hypertension prevalence among adults 30-79.
        Source: WHO GHO NCD_HYP_PREVALENCE_A
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--NCD_HYP_PREVALENCE_A.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    from collections import defaultdict
    country_data = defaultdict(list)
    for p in data:
        if p['value'] is not None:
            country_data[p['country']].append((p['year'], p['value']))
    early = {}
    recent = {}
    for c, dp in country_data.items():
        early_pts = [v for y, v in dp if 1990 <= y <= 1998]
        recent_pts = [v for y, v in dp if 2015 <= y <= 2019]
        if early_pts:
            early[c] = round(sum(early_pts) / len(early_pts), 1)
        if recent_pts:
            recent[c] = round(sum(recent_pts) / len(recent_pts), 1)
    both = [(c, early[c], recent[c]) for c in early if c in recent]
    print(f"Countries with early+recent data: {len(both)}")
    return both, country_data, early, recent


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Slope chart — shows change between two time windows
        - **Country selection**: Top 12 by recent prevalence + bottom 10 by change (biggest drops)
        - **Color**: by direction/magnitude of change
        - **Key story**: Eastern Europe (Lithuania, Ukraine, Bulgaria) has very high rates;
          South Korea, Luxembourg, Finland saw significant declines;
          Dominican Republic, South Africa, Argentina are rising
        """
    )
    return


@app.cell
def _(both, json):
    code_to_name = {
        'SRB':'Serbia','BGR':'Bulgaria','DOM':'Dominican Rep.','LTU':'Lithuania',
        'HRV':'Croatia','DMA':'Dominica','ARG':'Argentina','KNA':'St. Kitts & Nevis',
        'BIH':'Bosnia & Herz.','ZAF':'South Africa','UKR':'Ukraine','OMN':'Oman',
        'UZB':'Uzbekistan','BRA':'Brazil','ARE':'UAE','NER':'Niger',
        'CAF':'Cent. African Rep.','SDN':'Sudan','SUR':'Suriname','PRI':'Puerto Rico',
        'KAZ':'Kazakhstan','MOZ':'Mozambique','TTO':'Trinidad & Tobago',
        'LBR':'Liberia','FIN':'Finland','SLE':'Sierra Leone','MYS':'Malaysia',
        'DNK':'Denmark','VNM':'Vietnam','ISL':'Iceland','ECU':'Ecuador',
        'LUX':'Luxembourg','BEL':'Belgium','PNG':'Papua N. Guinea','ERI':'Eritrea',
        'KOR':'South Korea','PER':'Peru','LBN':'Lebanon','MAR':'Morocco',
        'MNE':'Montenegro','PAK':'Pakistan','LVA':'Latvia','DEU':'Germany',
        'FRA':'France','SWE':'Sweden'
    }
    both_sorted = sorted(both, key=lambda x: x[2], reverse=True)
    top_set = set(c for c, a, b in both_sorted[:12])
    change_sorted = sorted(both, key=lambda x: x[2]-x[1])
    bot_set = set(c for c, a, b in change_sorted[:10])
    combined = top_set | bot_set
    selected = [(c, a, b) for c, a, b in both if c in combined]
    selected.sort(key=lambda x: x[1], reverse=True)
    chart_data = [{'n': code_to_name.get(c, c), 'a': a, 'b': b} for c, a, b in selected]
    print(json.dumps(chart_data, separators=(",", ":")))
    return bot_set, both_sorted, change_sorted, chart_data, code_to_name, combined, selected, top_set


if __name__ == "__main__":
    app.run()
