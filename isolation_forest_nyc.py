import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


# ==========================
# Load NYC dataset
# ==========================

streets = pd.read_csv(
    "nyc_street_dataset_ml.csv"
)

print("NYC streets:", len(streets))


# ==========================
# Features
# ==========================

features = streets[
    [
        "length_miles",
        "crash_count",
        "crash_density",
        "degree_start",
        "degree_end",
        "neighbor_avg_crashes"
    ]
]


# ==========================
# Scale
# ==========================

scaler = StandardScaler()

X = scaler.fit_transform(features)


# ==========================
# Train Isolation Forest
# ==========================

model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(X)


# ==========================
# Predictions
# ==========================

streets["anomaly"] = model.predict(X)

streets["anomaly_score"] = (
    model.decision_function(X)
)


# ==========================
# Results
# ==========================

anomalies = streets[
    streets["anomaly"] == -1
].sort_values(
    "anomaly_score"
)


print()
print(
    "Total anomalies:",
    len(anomalies)
)

print()

print(
    "Anomaly percentage:",
    len(anomalies) / len(streets) * 100
)


print()

print(
    anomalies.head(20)
)


# ==========================
# Save
# ==========================

streets.to_csv(
    "nyc_predictions.csv",
    index=False
)


print()
print("Finished!")