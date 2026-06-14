import geopandas as gpd

truth = gpd.read_file(
    r"D:\bhumi\Vadnerbhairav\example_truths.geojson"
)

baseline = gpd.read_file(
    r"D:\bhumi\Vadnerbhairav\predictions.geojson"
)

optimized = gpd.read_file(
    r"D:\bhumi\bhume-starter-kit\bhume-starter-kit\optimized_predictions.geojson"
)

truth["plot_number"] = truth["plot_number"].astype(str)
baseline["plot_number"] = baseline["plot_number"].astype(str)
optimized["plot_number"] = optimized["plot_number"].astype(str)

baseline = baseline.set_index("plot_number")
optimized = optimized.set_index("plot_number")

for _, row in truth.iterrows():

    pn = str(row["plot_number"])

    if pn not in baseline.index:
        continue

    if pn not in optimized.index:
        continue

    t = row.geometry
    b = baseline.loc[pn].geometry
    o = optimized.loc[pn].geometry

    iou_b = b.intersection(t).area / b.union(t).area
    iou_o = o.intersection(t).area / o.union(t).area

    print(
        pn,
        "baseline=",
        round(iou_b, 3),
        "optimized=",
        round(iou_o, 3),
        "improvement=",
        round(iou_o - iou_b, 3)
    )