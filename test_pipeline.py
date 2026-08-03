from utils import get_street_dataset


streets = get_street_dataset()


print(
    streets[
        [
            "STREETNAME",
            "crash_count",
            "length_miles",
            "crash_density"
        ]
    ].head()
)


print(streets.shape)