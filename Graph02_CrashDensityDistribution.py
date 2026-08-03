import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

from utils import get_street_dataset


# -----------------------------------
# Load street dataset
# -----------------------------------

streets = get_street_dataset()


# -----------------------------------
# Remove streets with no crashes
# -----------------------------------

density_data = streets[
    streets["crash_density"] > 0
]


# -----------------------------------
# Calculate percentiles
# -----------------------------------

p90 = np.percentile(
    density_data["crash_density"],
    90
)

p95 = np.percentile(
    density_data["crash_density"],
    95
)

p99 = np.percentile(
    density_data["crash_density"],
    99
)


# -----------------------------------
# Create histogram
# -----------------------------------

plt.figure(figsize=(10,6))


sns.histplot(
    density_data["crash_density"],
    bins=50,
    log_scale=True
)


plt.axvline(
    p90,
    linestyle="--",
    label=f"90th percentile: {p90:.2f}"
)

plt.axvline(
    p95,
    linestyle="--",
    label=f"95th percentile: {p95:.2f}"
)

plt.axvline(
    p99,
    linestyle="--",
    label=f"99th percentile: {p99:.2f}"
)


plt.title(
    "Distribution of Crash Density Across Chicago Street Segments"
)

plt.xlabel(
    "Crashes per Mile"
)

plt.ylabel(
    "Number of Street Segments"
)


plt.legend()

plt.tight_layout()


plt.savefig(
    "figures/Graph02_CrashDensityDistribution.png",
    dpi=300
)


plt.show()


# -----------------------------------
# Print statistics
# -----------------------------------

print("\nCrash Density Statistics")

print(
    density_data["crash_density"]
    .describe()
)


print("\nPercentile Thresholds")

print(
    "90th percentile:",
    p90
)

print(
    "95th percentile:",
    p95
)

print(
    "99th percentile:",
    p99
)