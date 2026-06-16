import pandas as pd
import geopandas as gpd
from shapely.affinity import translate, rotate

from bhume import load, write_predictions

village = load(r"D:\bhumi\Malatavadi")
opt = pd.read_csv("optimizer_results.csv")

rows = []

for _, r in opt.iterrows():

    pn = str(r["plot_number"])

    if pn not in village.plots.index:
        continue

    geom = village.plots.loc[pn, "geometry"]

    rotated = rotate(
        geom,
        float(r["angle"]),
        origin="centroid"
    )

    shifted = translate(
        rotated,
        xoff=float(r["dx"]) / 111320,
        yoff=float(r["dy"]) / 111320
    )

    rows.append({
        "plot_number": pn,
        "status": r["status"],
        "confidence": float(r["confidence"]),
        "method_note": (
            f"boundary_optimizer "
            f"score={r['score']} "
            f"angle={r['angle']}"
        ),
        "geometry": shifted
    })

preds = gpd.GeoDataFrame(
    rows,
    crs="EPSG:4326"
)

write_predictions(
    "optimized_predictions.geojson",
    preds
)

print("Saved optimized_predictions.geojson")
print("plots =", len(preds))