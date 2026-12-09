import pandas as pd

from src.database import get_connection, DATABASE_PATH


def get_trip_summaries(database_path=DATABASE_PATH):
    connection = get_connection(database_path)

    # Aggregate costs for each trip.
    query = """
        WITH cost_summary AS (
            SELECT
                trip_id,
                SUM(amount_pln) AS total_cost_pln,
                SUM(amount_converted) AS total_cost
            FROM trip_costs
            GROUP BY trip_id
        )
        SELECT
            t.id AS trip_id,
            t.created_at,
            departure.name AS departure,
            departure.country AS departure_country,
            destination.name AS destination,
            destination.country AS destination_country,
            t.people,
            t.days,
            t.nights,
            t.fuel_consumption,
            t.round_trip,
            t.output_currency,
            t.exchange_date,
            r.transport_mode,
            r.distance_km * (1 + t.round_trip) AS distance_km,
            t.days * 24 AS total_hours,
            r.duration_hours * (1 + t.round_trip) AS travel_hours,
            t.days * 24 - r.duration_hours * (1 + t.round_trip)
                AS stay_hours,
            c.total_cost,
            c.total_cost_pln,
            c.total_cost_pln / t.people AS cost_per_person_pln,
            c.total_cost_pln / t.days AS cost_per_day_pln,
            (
                t.days * 24 - r.duration_hours * (1 + t.round_trip)
            ) / (t.days * 24) * 100 AS stay_efficiency,
            c.total_cost_pln / NULLIF(
                t.days * 24 - r.duration_hours * (1 + t.round_trip),
                0
            ) AS cost_per_stay_hour_pln
        FROM trips t
        JOIN routes r ON t.route_id = r.id
        JOIN locations departure ON r.departure_id = departure.id
        JOIN locations destination ON r.destination_id = destination.id
        JOIN cost_summary c ON t.id = c.trip_id
        ORDER BY t.id;
    """

    try:
        return pd.read_sql_query(query, connection)

    finally:
        connection.close()

def get_trip_details(trip_id=None, database_path=DATABASE_PATH):
    connection = get_connection(database_path)

    # Retrieve detailed costs and exchange rates.
    query = """
        SELECT
            c.trip_id,
            c.category,
            c.unit_price,
            c.quantity,
            c.original_amount,
            c.original_currency,
            e.rate_pln,
            c.amount_pln,
            c.amount_converted,
            t.output_currency,
            t.exchange_date
        FROM trip_costs c
        JOIN trips t ON c.trip_id = t.id
        JOIN trip_exchange_rates e
            ON c.trip_id = e.trip_id
            AND c.original_currency = e.currency
        WHERE (? IS NULL OR c.trip_id = ?)
        ORDER BY c.trip_id, c.id;
    """

    try:
        return pd.read_sql_query(
            query, connection, params=[trip_id, trip_id]
        )

    finally:
        connection.close()

def get_cost_breakdown():
    connection = get_connection()

    # Aggregate costs by category.
    query = """
        SELECT
            category,
            COUNT(DISTINCT trip_id) AS trip_count,
            SUM(amount_pln) AS total_cost_pln,
            AVG(amount_pln) AS average_cost_pln,
            MIN(amount_pln) AS min_cost_pln,
            MAX(amount_pln) AS max_cost_pln,
            SUM(amount_pln) * 100.0 / NULLIF(
                (SELECT SUM(amount_pln) FROM trip_costs),
                0
            ) AS cost_percentage
        FROM trip_costs
        GROUP BY category
        ORDER BY total_cost_pln DESC;
    """

    try:
        return pd.read_sql_query(query, connection)

    finally:
        connection.close()

def get_destination_statistics():
    connection = get_connection()

    # Aggregate costs for each trip.
    query = """
        WITH cost_summary AS (
            SELECT
                trip_id,
                SUM(amount_pln) AS total_cost_pln
            FROM trip_costs
            GROUP BY trip_id
        )
        SELECT
            destination.name AS destination,
            destination.country AS country,
            COUNT(t.id) AS trip_count,
            AVG(t.people) AS average_people,
            AVG(t.days) AS average_days,
            AVG(c.total_cost_pln) AS average_cost_pln,
            MIN(c.total_cost_pln) AS min_cost_pln,
            MAX(c.total_cost_pln) AS max_cost_pln,
            AVG(c.total_cost_pln / t.people)
                AS average_cost_per_person_pln,
            AVG(c.total_cost_pln / t.days)
                AS average_cost_per_day_pln,
            AVG(r.distance_km * (1 + t.round_trip))
                AS average_distance_km,
            AVG(
                r.duration_hours * (1 + t.round_trip)
            ) AS average_travel_hours
        FROM trips t
        JOIN routes r ON t.route_id = r.id
        JOIN locations destination
            ON r.destination_id = destination.id
        JOIN cost_summary c ON t.id = c.trip_id
        GROUP BY destination.id, destination.name, destination.country
        ORDER BY average_cost_per_person_pln ASC;
    """

    try:
        return pd.read_sql_query(query, connection)

    finally:
        connection.close()

def compare_trips(trip_ids):
    trip_ids = list(set(trip_ids))

    if len(trip_ids) < 2:
        raise ValueError("Select at least two different trips.")

    # Retrieve the selected trips.
    df = get_trip_summaries()
    df = df[df["trip_id"].isin(trip_ids)].copy()

    if len(df) != len(trip_ids):
        raise ValueError("One or more trips were not found.")

    # Calculate additional comparison metrics.
    df["cost_per_person_per_day_pln"] = (
        df["total_cost_pln"] / (df["people"] * df["days"])
    )

    columns = [
        "trip_id",
        "departure",
        "destination",
        "people",
        "days",
        "distance_km",
        "total_cost_pln",
        "cost_per_person_pln",
        "cost_per_day_pln",
        "cost_per_person_per_day_pln",
        "travel_hours",
        "stay_hours",
        "stay_efficiency",
        "cost_per_stay_hour_pln"
    ]

    return df[columns].sort_values(
        "cost_per_person_per_day_pln"
    ).reset_index(drop=True)

