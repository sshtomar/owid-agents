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
        # Drowning Death Rates by Country (2004) -- Methodology

        Dataset: who--SA_0000001441 (WHO GHO, Age-standardized drowning death rates per 100,000)
        Values may include both sexes combined or averaged across sex-disaggregated records.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "who--SA_0000001441.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    from collections import defaultdict
    iso3_names = {
        'AFG':'Afghanistan','ALB':'Albania','DZA':'Algeria','AGO':'Angola','ARG':'Argentina',
        'ARM':'Armenia','AUS':'Australia','AUT':'Austria','AZE':'Azerbaijan','BGD':'Bangladesh',
        'BLR':'Belarus','BEL':'Belgium','BLZ':'Belize','BEN':'Benin','BTN':'Bhutan',
        'BOL':'Bolivia','BIH':'Bosnia','BWA':'Botswana','BRA':'Brazil','BGR':'Bulgaria',
        'BFA':'Burkina Faso','BDI':'Burundi','CMR':'Cameroon','CAN':'Canada','CAF':'C.A.R.',
        'TCD':'Chad','CHL':'Chile','CHN':'China','COL':'Colombia','COM':'Comoros',
        'COG':'Congo Rep.','COD':'DR Congo','CRI':'Costa Rica','HRV':'Croatia','CUB':'Cuba',
        'CYP':'Cyprus','CZE':'Czechia','DNK':'Denmark','DJI':'Djibouti','DOM':'Dom. Republic',
        'ECU':'Ecuador','EGY':'Egypt','SLV':'El Salvador','ERI':'Eritrea','EST':'Estonia',
        'ETH':'Ethiopia','FJI':'Fiji','FIN':'Finland','FRA':'France','GAB':'Gabon',
        'GMB':'Gambia','GEO':'Georgia','DEU':'Germany','GHA':'Ghana','GRC':'Greece',
        'GRD':'Grenada','GTM':'Guatemala','GIN':'Guinea','GNB':'Guinea-Bissau','GUY':'Guyana',
        'HTI':'Haiti','HND':'Honduras','HUN':'Hungary','ISL':'Iceland','IND':'India',
        'IDN':'Indonesia','IRN':'Iran','IRQ':'Iraq','IRL':'Ireland','ISR':'Israel',
        'ITA':'Italy','JAM':'Jamaica','JPN':'Japan','JOR':'Jordan','KAZ':'Kazakhstan',
        'KEN':'Kenya','KIR':'Kiribati','PRK':'North Korea','KOR':'South Korea','KWT':'Kuwait',
        'KGZ':'Kyrgyzstan','LAO':'Laos','LBN':'Lebanon','LSO':'Lesotho','LBR':'Liberia',
        'LBY':'Libya','LTU':'Lithuania','LUX':'Luxembourg','MDG':'Madagascar','MWI':'Malawi',
        'MYS':'Malaysia','MDV':'Maldives','MLI':'Mali','MLT':'Malta','MHL':'Marshall Is.',
        'MRT':'Mauritania','MUS':'Mauritius','MEX':'Mexico','FSM':'Micronesia','MDA':'Moldova',
        'MCO':'Monaco','MNG':'Mongolia','MAR':'Morocco','MOZ':'Mozambique','MMR':'Myanmar',
        'NAM':'Namibia','NRU':'Nauru','NPL':'Nepal','NZL':'New Zealand','NIC':'Nicaragua',
        'NER':'Niger','NGA':'Nigeria','NOR':'Norway','OMN':'Oman','PAK':'Pakistan',
        'PAN':'Panama','PNG':'Papua NG','PRY':'Paraguay','PER':'Peru','PHL':'Philippines',
        'POL':'Poland','PRT':'Portugal','QAT':'Qatar','ROU':'Romania','RUS':'Russia',
        'RWA':'Rwanda','WSM':'Samoa','SAU':'Saudi Arabia','SEN':'Senegal','SLE':'Sierra Leone',
        'SGP':'Singapore','SVK':'Slovakia','SVN':'Slovenia','SLB':'Solomon Is.','SOM':'Somalia',
        'ZAF':'South Africa','ESP':'Spain','LKA':'Sri Lanka','SDN':'Sudan','SUR':'Suriname',
        'SWZ':'Eswatini','SWE':'Sweden','CHE':'Switzerland','SYR':'Syria','TJK':'Tajikistan',
        'TZA':'Tanzania','THA':'Thailand','TLS':'Timor-Leste','TGO':'Togo','TON':'Tonga',
        'TTO':'Trinidad','TUN':'Tunisia','TKM':'Turkmenistan','TUV':'Tuvalu','UGA':'Uganda',
        'UKR':'Ukraine','ARE':'UAE','GBR':'UK','USA':'USA','URY':'Uruguay','UZB':'Uzbekistan',
        'VUT':'Vanuatu','VEN':'Venezuela','VNM':'Vietnam','YEM':'Yemen',
        'ZMB':'Zambia','ZWE':'Zimbabwe','CIV':"Cote d'Ivoire",'AND':'Andorra',
        'ATG':'Antigua','DMA':'Dominica','VCT':'St. Vincent','LCA':'St. Lucia',
        'KNA':'St. Kitts','COK':'Cook Is.','NIU':'Niue','SYC':'Seychelles',
        'MKD':'N. Macedonia'
    }
    vals = defaultdict(list)
    for p in data:
        if p["year"] == 2004:
            vals[p["country"]].append(p["value"])
    avgs = [(code, sum(v) / len(v)) for code, v in vals.items()]
    avgs.sort(key=lambda x: x[1], reverse=True)
    top30 = avgs[:30]
    chart_data = [{"n": iso3_names.get(c, c), "v": round(v, 1)} for c, v in top30]
    print(f"Top 30: {len(chart_data)}")
    return (chart_data,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — ranked comparison for a single time point
        - **Country selection**: Top 30 by 2004 age-standardized drowning death rate
        - **Time range**: 2004 (most complete year in dataset; 2002-2004 available)
        - **Highlights**: Sub-Saharan Africa and Central Africa dominate; small island nations
          (Nauru, Seychelles) have high rates from their maritime environments; Belarus and Russia
          notable for high rates in a European context
        """
    )
    return


@app.cell
def _(json, chart_data):
    print(json.dumps(chart_data, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
