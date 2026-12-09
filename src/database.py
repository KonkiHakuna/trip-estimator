import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent.parent / "trips.db"


def get_connection(database_path=DATABASE_PATH):
    # Connect to the SQLite database.
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database(database_path=DATABASE_PATH):
    # Create the database tables.
    connection = get_connection(database_path)
    cursor = connection.cursor()

    try:
        cursor.execute("BEGIN")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                country TEXT,
                country_code TEXT,
                latitude REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90),
                longitude REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180),
                UNIQUE (name, latitude, longitude)
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS routes (
                id INTEGER PRIMARY KEY,
                departure_id INTEGER NOT NULL REFERENCES locations(id),
                destination_id INTEGER NOT NULL REFERENCES locations(id),
                distance_km REAL NOT NULL CHECK (distance_km >= 0),
                duration_hours REAL NOT NULL CHECK (duration_hours >= 0),
                transport_mode TEXT NOT NULL,
                fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY,
                route_id INTEGER NOT NULL REFERENCES routes(id),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                people INTEGER NOT NULL CHECK (people > 0),
                days REAL NOT NULL CHECK (days > 0),
                nights INTEGER NOT NULL CHECK (nights >= 0),
                fuel_consumption REAL NOT NULL CHECK (fuel_consumption > 0),
                round_trip INTEGER NOT NULL CHECK (round_trip IN (0, 1)),
                output_currency TEXT NOT NULL,
                exchange_date TEXT NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trip_costs (
                id INTEGER PRIMARY KEY,
                trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
                category TEXT NOT NULL,
                unit_price REAL NOT NULL CHECK (unit_price >= 0),
                quantity REAL NOT NULL CHECK (quantity >= 0),
                original_amount REAL NOT NULL CHECK (original_amount >= 0),
                original_currency TEXT NOT NULL,
                amount_pln REAL NOT NULL CHECK (amount_pln >= 0),
                amount_converted REAL NOT NULL CHECK (amount_converted >= 0),
                UNIQUE (trip_id, category)
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trip_exchange_rates (
                trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
                currency TEXT NOT NULL,
                rate_pln REAL NOT NULL CHECK (rate_pln > 0),
                PRIMARY KEY (trip_id, currency)
            );
        """)

        # Create indexes for foreign key lookups.
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_routes_departure
            ON routes(departure_id);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_routes_destination
            ON routes(destination_id);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_trips_route
            ON trips(route_id);
        """)

        connection.commit()

    except sqlite3.Error as e:
        print(f"Error: {e}")
        connection.rollback()
        raise

    finally:
        connection.close()

def save_location(connection, location):
    cursor = connection.cursor()

    name = location["name"]
    country = location["country"]
    country_code = location["country_code"]
    longitude = location["coordinates"][0]
    latitude = location["coordinates"][1]

    # Insert the location if it does not exist.
    cursor.execute("""
        INSERT INTO locations (
            name, country, country_code, latitude, longitude
        )
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT (name, latitude, longitude) DO NOTHING;
    """, (name, country, country_code, latitude, longitude))

    # Retrieve the location ID.
    cursor.execute("""
        SELECT id FROM locations
        WHERE name = ? AND latitude = ? AND longitude = ?;
    """, (name, latitude, longitude))

    return cursor.fetchone()[0]

def save_route(connection, departure_id, destination_id, route):
    cursor = connection.cursor()

    # Insert the route into the database.
    cursor.execute("""
        INSERT INTO routes (
            departure_id,
            destination_id,
            distance_km,
            duration_hours,
            transport_mode
        )
        VALUES (?, ?, ?, ?, ?);
    """, (
        departure_id,
        destination_id,
        route["distance_km"],
        route["duration_hours"],
        "driving-car"
    ))

    return cursor.lastrowid

def save_trip(connection, route_id, trip, result):
    cursor = connection.cursor()

    # Insert the trip parameters.
    cursor.execute("""
        INSERT INTO trips (
            route_id,
            people,
            days,
            nights,
            fuel_consumption,
            round_trip,
            output_currency,
            exchange_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        route_id,
        trip.people,
        trip.days,
        trip.nights,
        trip.fuel_consumption,
        1,
        result["currency"],
        result["exchange_date"]
    ))

    return cursor.lastrowid

def save_trip_costs(connection, trip_id, trip, result):
    cursor = connection.cursor()

    fuel_quantity = (
        result["distance_km"] * trip.fuel_consumption / 100
    )

    # Prepare unit prices and quantities.
    cost_details = {
        "Fuel": (trip.fuel_price.amount, fuel_quantity),
        "Accommodation": (trip.price_per_night.amount, trip.nights),
        "Food": (
            trip.food_per_person_per_day.amount,
            trip.people * trip.days
        ),
        "Road fees": (trip.road_fees.amount, 1),
        "Parking": (trip.parking.amount, 1),
        "Attractions": (trip.attractions_per_person.amount, trip.people),
        "Other": (trip.other_costs.amount, 1)
    }

    # Prepare cost records.
    records = []

    for category, money in result["original_costs"].items():
        unit_price, quantity = cost_details[category]

        records.append((
            trip_id,
            category,
            unit_price,
            quantity,
            money.amount,
            money.currency,
            result["costs_pln"][category],
            result["costs"][category]
        ))

    # Insert all cost records.
    cursor.executemany("""
        INSERT INTO trip_costs (
            trip_id,
            category,
            unit_price,
            quantity,
            original_amount,
            original_currency,
            amount_pln,
            amount_converted
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, records)

def save_exchange_rates(connection, trip_id, result):
    cursor = connection.cursor()

    # Prepare exchange rate records.
    records = []

    for currency, rate in result["exchange_rates"].items():
        records.append((trip_id, currency, rate))

    # Insert the exchange rates.
    cursor.executemany("""
        INSERT INTO trip_exchange_rates (
            trip_id,
            currency,
            rate_pln
        )
        VALUES (?, ?, ?);
    """, records)

def save_trip_scenario(trip, result, database_path=DATABASE_PATH):
    connection = get_connection(database_path)

    try:
        # Start the transaction.
        connection.execute("BEGIN")

        departure_id = save_location(
            connection, result["departure_location"]
        )

        destination_id = save_location(
            connection, result["destination_location"]
        )

        route_id = save_route(
            connection,
            departure_id,
            destination_id,
            result["route"]
        )

        trip_id = save_trip(
            connection, route_id, trip, result
        )

        save_trip_costs(connection, trip_id, trip, result)
        save_exchange_rates(connection, trip_id, result)

        # Commit the complete trip scenario.
        connection.commit()

        return trip_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()