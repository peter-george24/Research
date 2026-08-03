import matplotlib.pyplot as plt
import seaborn as sns

from utils import get_street_dataset


# -------------------------------
# Load data
# -------------------------------

streets = get_street_dataset()


# -------------------------------
# Remove streets with zero crashes
# -------------------------------

crash_data = streets[
    streets["crash_count"] > 0
]


# -------------------------------
# Create figure
# -------------------------------

plt.figure(figsize=(10,6))


sns.histplot(
    crash_data["crash_count"],
    bins=50,
    log_scale=True
)


plt.title(
    "Distribution of Crash Counts Across Chicago Street Segments"
)

plt.xlabel(
    "Number of Crashes per Street Segment"
)

plt.ylabel(
    "Number of Street Segments"
)


plt.tight_layout()


# Save

plt.savefig(
    "figures/Graph01_CrashCountDistribution.png",
    dpi=300
)


plt.show()


# -------------------------------
# Print statistics
# -------------------------------

print("\nCrash Count Statistics")

print(
    crash_data["crash_count"]
    .describe()
)