from bhume import load
import rasterio
import numpy as np
from rasterio.features import rasterize
from shapely.affinity import translate, rotate
from bhume.geo import geom_to_imagery_crs
import pandas as pd

# MALATAVADI

village = load(r"D:\bhumi\Malatavadi")

with rasterio.open(village.boundaries_path) as src:

    boundary_mask = src.read(1)

    results = []

    truth_plots = [
        "1177",
        "1763",
        "1966"
    ]

    for pn in truth_plots:

        row = village.plots.loc[pn]
        plot = row.geometry

        best_score = -1
        best_dx = 0
        best_dy = 0
        best_angle = 0

        for angle in range(-12, 13, 3):

            rotated = rotate(
                plot,
                angle,
                origin="centroid"
            )

            for dx in range(-20, 21, 5):
                for dy in range(-20, 21, 5):

                    shifted = translate(
                        rotated,
                        xoff=dx / 111320,
                        yoff=dy / 111320
                    )

                    g = geom_to_imagery_crs(src, shifted)

                    edge = rasterize(
                        [(g.boundary, 1)],
                        out_shape=boundary_mask.shape,
                        transform=src.transform,
                        fill=0
                    )

                    overlap = np.logical_and(
                        edge > 0,
                        boundary_mask > 0
                    )

                    score = overlap.sum() / max(edge.sum(), 1)

                    if score > best_score:
                        best_score = score
                        best_dx = dx
                        best_dy = dy
                        best_angle = angle

        if best_score >= 0.45:
            status = "corrected"
            confidence = 0.90

        elif best_score >= 0.30:
            status = "corrected"
            confidence = 0.70

        elif best_score >= 0.20:
            status = "corrected"
            confidence = 0.50

        else:
            status = "flagged"
            confidence = 0.20

        results.append(
            (
                pn,
                round(best_score, 3),
                best_dx,
                best_dy,
                best_angle,
                status,
                confidence
            )
        )

        print(
            pn,
            round(best_score, 3),
            best_dx,
            best_dy,
            best_angle,
            status,
            confidence
        )

print("\nDONE")
print("plots processed =", len(results))

pd.DataFrame(
    results,
    columns=[
        "plot_number",
        "score",
        "dx",
        "dy",
        "angle",
        "status",
        "confidence"
    ]
).to_csv(
    "optimizer_results.csv",
    index=False
)

print("Saved optimizer_results.csv")