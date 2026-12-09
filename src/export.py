from pathlib import Path

from src.database import DATABASE_PATH
from src.analytics import get_trip_summaries, get_trip_details


EXPORT_PATH = Path(__file__).resolve().parent.parent / "exports"


def export_data(database_path=DATABASE_PATH, export_path=EXPORT_PATH):
    # Create the export directory.
    export_path.mkdir(parents=True, exist_ok=True)

    # Extract the analytical datasets.
    trips = get_trip_summaries(database_path)
    costs = get_trip_details(database_path=database_path)

    # Export the datasets to CSV files.
    trips.to_csv(
        export_path / "trips.csv",
        index=False,
        encoding="utf-8-sig"
    )

    costs.to_csv(
        export_path / "costs.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Exported {len(trips)} trips.")
    print(f"Exported {len(costs)} cost records.")
    print(f"Export directory: {export_path}")


if __name__ == "__main__":
    export_data()