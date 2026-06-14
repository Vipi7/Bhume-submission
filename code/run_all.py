from bhume import load, score, write_predictions
from bhume.baseline import global_median_shift

villages = [
    r"D:\bhumi\Vadnerbhairav",
    r"D:\bhumi\Malatavadi"
]

for village_path in villages:

    village = load(village_path)

    preds = global_median_shift(village)

    output = village_path + r"\predictions.geojson"

    write_predictions(output, preds)

    print("\n====================")
    print(village.slug)
    print("====================")
    print(score(preds, village))