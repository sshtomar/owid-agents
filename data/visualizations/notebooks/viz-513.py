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
        # Threatened Fish Species by Country — Methodology

        This notebook documents the data pipeline behind viz-513.
        """
    )
    return


@app.cell
def _(json, mo):
    dataset_path = mo.notebook_location() / "public" / "catalog" / "datasets" / "wb--EN-FSH-THRD-NO.json"
    raw = json.loads(dataset_path.read_text())
    meta = raw["meta"]
    data = raw["data"]
    print(f"Loaded {len(data)} data points: {meta['title']}")
    return data, meta, raw


@app.cell
def _(data):
    exclude_keywords = [
        "income", "states", "dividend", "Heavily", "Least", "IDA", "Post-", "Pre-",
        "Early-", "Late-", "Euro area", "Arab", "Caribbean", "Central", "East",
        "South", "Middle", "Sub-", "North", "Europe", "Africa", "Asia", "Pacific",
        "America", "World", "OECD", "Fragility", "Conflict", "IBRD"
    ]

    def is_country(name):
        return not any(kw.lower() in name.lower() for kw in exclude_keywords)

    c2022 = [(p["countryName"], p["value"]) for p in data
             if p["year"] == 2022 and p["value"] is not None and is_country(p["countryName"])]
    c2022.sort(key=lambda x: x[1], reverse=True)
    print(f"Countries with 2022 data: {len(c2022)}")
    print(f"Top 10: {c2022[:10]}")
    return (c2022,)


@app.cell
def _(mo):
    mo.md(
        """
        ## Design Rationale

        - **Chart type**: Horizontal bar chart — straightforward count comparison
        - **Country selection**: Top 20 countries by IUCN-listed threatened fish species (2022)
        - **Story**: Megadiverse tropical countries (Indonesia, Brazil, India) host the most threatened freshwater and coastal fish species, partly because their greater fish diversity means more species are at risk — but also because deforestation, pollution, and overfishing are most acute there
        """
    )
    return


@app.cell
def _(json, c2022):
    top20 = [{"n": n, "v": int(v)} for n, v in c2022[:20]]
    print(json.dumps(top20, separators=(",", ":")))
    return (top20,)


if __name__ == "__main__":
    app.run()
