from pathlib import Path

from src.analytics import get_trip_summaries, get_trip_details


EXPORT_PATH = Path(__file__).resolve().parent.parent / "exports"


def export_data():
    # Create the export directory.
    EXPORT_PATH.mkdir(exist_ok=True)

    # Extract the analytical datasets.
    trips = get_trip_summaries()
    costs = get_trip_details()

    # Export the datasets to CSV files.
    trips.to_csv(
        EXPORT_PATH / "trips.csv",
        index=False,
        encoding="utf-8-sig"
    )

    costs.to_csv(
        EXPORT_PATH / "costs.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Exported {len(trips)} trips.")
    print(f"Exported {len(costs)} cost records.")
    print(f"Export directory: {EXPORT_PATH}")


if __name__ == "__main__":
    export_data()