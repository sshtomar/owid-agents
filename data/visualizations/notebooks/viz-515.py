import marimo

__generated_with = "0.9.0"
app = marimo.App()


@app.cell
def __():
    import marimo as mo
    import json
    import pathlib
    return mo, json, pathlib


@app.cell
def __(json, pathlib):
    male_raw = json.loads(pathlib.Path("data/catalog/datasets/wb--SH-STA-SUIC-MA-P5.json").read_text())
    female_raw = json.loads(pathlib.Path("data/catalog/datasets/wb--SH-STA-SUIC-FE-P5.json").read_text())

    exclude_keywords = [
        "World", "Africa", "Asia", "Europe", "OECD", "income", "dividend", "Arab",
        "Euro", "Caribbean", "Pacific", "Latin", "Sub-Saharan", "East Asia",
        "Middle East", "North America", "IDA", "IBRD", "Heavily", "Least",
        "Small", "states", "development", "South Asia", "FCV", "Conflict",
        "demographic", "Fragile"
    ]

    def is_country(name):
        return not any(kw.lower() in name.lower() for kw in exclude_keywords)

    m_2021 = {
        d["countryName"]: round(d["value"], 1)
        for d in male_raw["data"]
        if d["year"] == 2021
        and d["value"] is not None
        and len(d["country"]) == 2
        and is_country(d["countryName"])
    }
    f_2021 = {
        d["countryName"]: round(d["value"], 1)
        for d in female_raw["data"]
        if d["year"] == 2021
        and d["value"] is not None
        and len(d["country"]) == 2
        and is_country(d["countryName"])
    }

    common = set(m_2021.keys()) & set(f_2021.keys())
    scatter_data = sorted(
        [{"n": c, "m": m_2021[c], "f": f_2021[c]} for c in common],
        key=lambda x: x["n"]
    )
    print(f"Countries with both male and female 2021 data: {len(scatter_data)}")
    return scatter_data, m_2021, f_2021, common


@app.cell
def __(scatter_data):
    # Key observations
    # X axis: female rate (0-20), Y axis: male rate (0-55)
    # Nearly all countries cluster below 3:1 ratio (male:female)
    # Korea, Rep. is the outlier with highest female rate (16.9) AND very high male (38.2)
    # India and Japan stand out: India female 11.2 (among highest), Japan female 11.5
    # Belarus/Cabo Verde/Guyana have extremely high male rates but moderate female
    # China: m=10.3, f=7.5 — near 1.5:1, unlike most countries
    # Reference lines at 1:1, 2:1, 3:1, 4:1 ratios show the gender gap pattern

    extremes = sorted(scatter_data, key=lambda x: x["f"], reverse=True)[:5]
    print("Highest female rates:", extremes)

    high_male = sorted(scatter_data, key=lambda x: x["m"], reverse=True)[:5]
    print("Highest male rates:", high_male)

    # Countries above 2:1 female rate
    high_f = [d for d in scatter_data if d["f"] >= 10]
    print(f"Countries with female rate >= 10/100k: {len(high_f)}")
    print(high_f)
    return extremes, high_male, high_f


@app.cell
def __():
    # Design notes:
    # - Scatter plot with female rate on X, male rate on Y
    # - Reference diagonal lines at 1:1, 2:1, 3:1, 4:1 gender ratios
    # - Color dots by male:female ratio: near 1:1 = neutral gray, >2:1 = blue, >3:1 = teal, >4:1 = dark
    # - Annotate notable outliers: Korea (extreme female), India/Japan (high female+male),
    #   Eswatini/Guyana (extreme male), Belarus (high male, low female)
    # - Hover shows country name, male rate, female rate, and ratio
    # - Source: World Bank SH.STA.SUIC.MA.P5 and SH.STA.SUIC.FE.P5, 2021
    pass
