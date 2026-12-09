from src.trip import Money, TripInput, calculate_trip
from src.routes import get_coordinates, get_route
from src.exchange_rates import (
    fetch_exchange_rates,
    transform_exchange_rates
)
from src.database import (
    DATABASE_PATH,
    initialize_database,
    save_trip_scenario
)
from src.export import EXPORT_PATH, export_data


DEMO_DATABASE_PATH = DATABASE_PATH.with_name("demo_trips.db")
DEMO_EXPORT_PATH = EXPORT_PATH / "demo"


DESTINATIONS = [
    ("Prague, Czechia", "CZK"),
    ("Brno, Czechia", "CZK"),
    ("Berlin, Germany", "EUR"),
    ("Dresden, Germany", "EUR"),
    ("Vienna, Austria", "EUR"),
    ("Bratislava, Slovakia", "EUR"),
    ("Budapest, Hungary", "HUF"),
    ("Krakow, Poland", "PLN"),
    ("Gdansk, Poland", "PLN"),
    ("Wroclaw, Poland", "PLN")
]


# Accommodation, food, daily parking and attractions.
PRICE_PROFILES = {
    "PLN": (250, 80, 30, 100),
    "EUR": (80, 25, 10, 30),
    "CZK": (1500, 350, 150, 500),
    "HUF": (25000, 8000, 3000, 10000)
}


# People, days, nights, fuel consumption and accommodation multiplier.
VARIANTS = [
    (1, 3, 2, 6, 0.8),
    (2, 3, 2, 7, 1.0),
    (2, 4, 3, 7, 1.0),
    (2, 5, 4, 7, 1.0),
    (4, 4, 3, 8, 1.4),
    (4, 7, 6, 8, 1.6)
]


def generate_demo_data():
    if DEMO_DATABASE_PATH.exists():
        raise FileExistsError("Demo database already exists.")

    # Fetch shared exchange rates and departure information.
    data = fetch_exchange_rates()

    if data is None:
        raise ValueError("Exchange rates unavailable.")

    exchange_rates = transform_exchange_rates(data)
    departure = get_coordinates("Warsaw, Poland")

    if departure is None:
        raise ValueError("Departure not found.")

    initialize_database(DEMO_DATABASE_PATH)

    for destination_name, currency in DESTINATIONS:
        # Fetch the destination and route once.
        destination = get_coordinates(destination_name)

        if destination is None:
            raise ValueError(f"Location not found: {destination_name}")

        route = get_route(
            departure["coordinates"],
            destination["coordinates"]
        )

        if route is None:
            raise ValueError(f"Route not found: {destination_name}")

        accommodation, food, parking, attractions = (
            PRICE_PROFILES[currency]
        )

        # Generate the trip variants.
        for index, variant in enumerate(VARIANTS):
            people, days, nights, consumption, multiplier = variant

            output_currency = ("PLN", "EUR", currency)[index % 3]

            trip = TripInput(
                departure="Warsaw",
                destination=destination_name,
                people=people,
                days=days,
                nights=nights,
                fuel_consumption=consumption,
                fuel_price=Money(6.5, "PLN"),
                price_per_night=Money(
                    accommodation * multiplier, currency
                ),
                food_per_person_per_day=Money(food, currency),
                road_fees=Money(
                    30 if currency == "PLN" else 100, "PLN"
                ),
                parking=Money(parking * days, currency),
                attractions_per_person=Money(attractions, currency),
                other_costs=Money(50 + 25 * people, "PLN"),
                output_currency=output_currency
            )

            result = calculate_trip(
                trip,
                departure,
                destination,
                route,
                exchange_rates
            )

            trip_id = save_trip_scenario(
                trip,
                result,
                DEMO_DATABASE_PATH
            )

            print(f"Generated trip {trip_id}: {destination_name}")

    # Export the demonstration datasets.
    export_data(DEMO_DATABASE_PATH, DEMO_EXPORT_PATH)


if __name__ == "__main__":
    generate_demo_data()