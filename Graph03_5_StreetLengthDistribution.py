import matplotlib.pyplot as plt
import numpy as np

from utils import get_street_dataset


# Load dataset

streets = get_street_dataset()


# Only streets with crashes

streets = streets[
    streets["crash_count"] > 0
]


lengths = streets["length_miles"]


# Percentiles

p1 = np.percentile(lengths, 1)
p5 = np.percentile(lengths, 5)
p10 = np.percentile(lengths, 10)


# Plot

plt.figure(figsize=(10,6))


plt.hist(
    lengths,
    bins=50,
    log=True
)


plt.axvline(
    p1,
    linestyle="--",
    label=f"1st percentile: {p1:.4f} miles"
)

plt.axvline(
    p5,
    linestyle="--",
    label=f"5th percentile: {p5:.4f} miles"
)

plt.axvline(
    p10,
    linestyle="--",
    label=f"10th percentile: {p10:.4f} miles"
)


plt.title(
    "Distribution of Chicago Street Segment Lengths"
)

plt.xlabel(
    "Street Segment Length (miles)"
)

plt.ylabel(
    "Number of Street Segments"
)


plt.legend()

plt.tight_layout()


plt.savefig(
    "figures/Graph03_5_StreetLengthDistribution.png",
    dpi=300
)


plt.show()


print("\nLength Statistics")

print(
    lengths.describe()
)


print("\nPercentiles")

print("1%:",p1)
print("5%:",p5)
print("10%:",p10)