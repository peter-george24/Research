import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

from utils import get_street_dataset


# -----------------------------------
# Load dataset
# -----------------------------------

streets = get_street_dataset()

# -----------------------------------
# Ensure output folder exists
# -----------------------------------

output_dir = Path(__file__).resolve().parent / "figures"
output_dir.mkdir(parents=True, exist_ok=True)

# Remove streets without crashes
streets = streets[
    streets["crash_density"] > 0
]


# -----------------------------------
# Calculate threshold
# -----------------------------------

p95 = np.percentile(
    streets["crash_density"],
    95
)

high_density = streets[
    streets["crash_density"] >= p95
]


# -----------------------------------
# Create scatter plot
# -----------------------------------

plt.figure(figsize=(10,6))


plt.scatter(
    streets["length_miles"],
    streets["crash_density"],
    alpha=0.3
)


plt.scatter(
    high_density["length_miles"],
    high_density["crash_density"],
    alpha=0.8,
    label="Top 5% Crash Density"
)


plt.xscale("log")
plt.yscale("log")


plt.xlabel(
    "Street Segment Length (miles)"
)

plt.ylabel(
    "Crash Density (Crashes per Mile)"
)

plt.title(
    "Relationship Between Street Length and Crash Density"
)

plt.legend()

plt.tight_layout()

plt.savefig(
    output_dir / "Graph04_LengthVsCrashDensity.png",
    dpi=300
)

plt.show()


# -----------------------------------
# Print statistics
# -----------------------------------

print("\nHigh Density Segment Statistics")

print(
    high_density[
        [
            "STREET_NAM",
            "length_miles",
            "crash_count",
            "crash_density"
        ]
    ]
    .sort_values(
        "crash_density",
        ascending=False
    )
    .head(20)
)