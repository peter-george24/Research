import pandas as pd

from sklearn.metrics import precision_score, recall_score, f1_score


streets = pd.read_csv(
    "street_dataset_predictions.csv"
)


# -----------------------------
# Traditional hotspot baseline
# -----------------------------

threshold = streets[
    "crash_density"
].quantile(0.95)


streets["traditional_hotspot"] = (
    streets["crash_density"] >= threshold
)


# -----------------------------
# ML predictions
# -----------------------------

streets["ml_hotspot"] = (
    streets["anomaly"] == -1
)


# -----------------------------
# Metrics
# -----------------------------

precision = precision_score(
    streets["traditional_hotspot"],
    streets["ml_hotspot"]
)


recall = recall_score(
    streets["traditional_hotspot"],
    streets["ml_hotspot"]
)


f1 = f1_score(
    streets["traditional_hotspot"],
    streets["ml_hotspot"]
)


print("Traditional threshold:")
print(threshold)

print()

print("Precision:", precision)
print("Recall:", recall)
print("F1 Score:", f1)


# overlap

overlap = (
    streets["traditional_hotspot"]
    &
    streets["ml_hotspot"]
).sum()


print()

print(
    "Overlapping hotspots:",
    overlap
)