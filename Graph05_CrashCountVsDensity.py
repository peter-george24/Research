import matplotlib.pyplot as plt
import numpy as np

from utils import get_street_dataset


# -----------------------------------
# Load dataset
# -----------------------------------

streets = get_street_dataset()


# Remove zero crash segments

streets = streets[
    streets["crash_count"] > 0
]


# -----------------------------------
# Calculate thresholds
# -----------------------------------

count_threshold = np.percentile(
    streets["crash_count"],
    95
)

density_threshold = np.percentile(
    streets["crash_density"],
    95
)


# Create groups

high_count = streets[
    streets["crash_count"] >= count_threshold
]


high_density = streets[
    streets["crash_density"] >= density_threshold
]


both = streets[
    (streets["crash_count"] >= count_threshold)
    &
    (streets["crash_density"] >= density_threshold)
]


hidden = streets[
    (streets["crash_count"] < count_threshold)
    &
    (streets["crash_density"] >= density_threshold)
]


# -----------------------------------
# Scatter plot
# -----------------------------------

plt.figure(figsize=(10,6))


plt.scatter(
    streets["crash_count"],
    streets["crash_density"],
    alpha=0.25,
    label="All segments"
)


plt.scatter(
    both["crash_count"],
    both["crash_density"],
    label="High count + High density"
)


plt.scatter(
    hidden["crash_count"],
    hidden["crash_density"],
    label="High density only"
)


plt.xscale("log")
plt.yscale("log")


plt.xlabel(
    "Crash Count per Street Segment"
)


plt.ylabel(
    "Crash Density (Crashes per Mile)"
)


plt.title(
    "Crash Count vs Crash Density Across Chicago Street Segments"
)


plt.legend()


plt.tight_layout()


plt.savefig(
    "figures/Graph05_CrashCountVsDensity.png",
    dpi=300
)


plt.show()


# -----------------------------------
# Print hidden hotspots
# -----------------------------------

print("\nPotential Hidden Hotspots")

print(
    hidden[
        [
            "STREET_NAM",
            "crash_count",
            "length_miles",
            "crash_density"
        ]
    ]
    .sort_values(
        "crash_density",
        ascending=False
    )
    .head(20)
)


print("\nThresholds")

print(
    "95th percentile crash count:",
    count_threshold
)

print(
    "95th percentile crash density:",
    density_threshold
)