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
    mo.md("# Secondary School Enrollment 2000 vs 2023 -- Methodology")
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "unesco--GER-2.json"
    raw = json.loads(dataset_path.read_text())
    data = raw["data"]
    print(f"Loaded {len(data)} data points")
    return data, raw


@app.cell
def _(data):
    iso3 = {
        "AFG": "Afghanistan", "AGO": "Angola", "BFA": "Burkina Faso", "BTN": "Bhutan",
        "COD": "DR Congo", "ETH": "Ethiopia", "GHA": "Ghana", "GIN": "Guinea",
        "IDN": "Indonesia", "IND": "India", "KEN": "Kenya", "KHM": "Cambodia",
        "MAR": "Morocco", "MDG": "Madagascar", "MLI": "Mali", "MOZ": "Mozambique",
        "MWI": "Malawi", "NER": "Niger", "PAK": "Pakistan", "RWA": "Rwanda",
        "SDN": "Sudan", "SEN": "Senegal", "SLE": "Sierra Leone", "TCD": "Chad",
        "TZA": "Tanzania", "UGA": "Uganda", "ZAF": "South Africa", "ZMB": "Zambia",
        "ZWE": "Zimbabwe", "VNM": "Vietnam", "NPL": "Nepal", "DEU": "Germany",
        "FRA": "France", "KOR": "South Korea",
    }
    country_data = {}
    for row in data:
        c = row["countryName"]
        name = iso3.get(c, None) if (len(c) == 3 and c.isupper()) else c
        if name is None:
            continue
        if name not in country_data:
            country_data[name] = {}
        country_data[name][row["year"]] = row["value"]
    slope = []
    for c, years in country_data.items():
        v2000 = years.get(2000) or years.get(2001) or years.get(2002)
        v_rec = years.get(2023) or years.get(2022) or years.get(2021)
        if v2000 and v_rec and v2000 > 0 and v_rec > 0:
            slope.append({"n": c, "a": round(v2000, 1), "b": round(v_rec, 1)})
    slope.sort(key=lambda x: x["a"])
    print(f"Countries: {len(slope)}")
    return (slope,)


@app.cell
def _(json, slope):
    print(json.dumps(slope, separators=(",", ":")))
    return


if __name__ == "__main__":
    app.run()
