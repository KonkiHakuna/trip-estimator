import sqlite3

from src.trip import Money, TripInput, estimate_trip
from src.database import initialize_database, save_trip_scenario

def input_money(label, default_currency):
    # Collect an amount and its currency.
    amount = float(input(f"{label}: "))

    currency = input(
        f"Currency [{default_currency}]: "
    ).strip().upper()

    if not currency:
        currency = default_currency

    return Money(amount, currency)


def collect_trip_input():
    # Collect all required trip parameters.
    departure = input("Departure: ")
    destination = input("Destination: ")

    people = int(input("Number of people: "))
    days = float(input("Total trip duration in days: "))
    nights = int(input("Number of nights: "))

    output_currency = input(
        "Output currency [PLN]: "
    ).strip().upper() or "PLN"

    print("\n---------- TRANSPORT ----------")

    fuel_consumption = float(
        input("Fuel consumption (l/100 km): ")
    )

    fuel_price = input_money(
        "Fuel price per litre", output_currency
    )

    road_fees = input_money(
        "Total road fees", output_currency
    )

    parking = input_money(
        "Total parking costs", output_currency
    )

    print("\n---------- STAY ----------")

    price_per_night = input_money(
        "Accommodation cost per night for the group",
        output_currency
    )

    food_per_person_per_day = input_money(
        "Food cost per person per day",
        output_currency
    )

    attractions_per_person = input_money(
        "Attraction costs per person",
        output_currency
    )

    other_costs = input_money(
        "Total other costs", output_currency
    )

    return TripInput(
        departure=departure,
        destination=destination,
        people=people,
        days=days,
        nights=nights,
        fuel_consumption=fuel_consumption,
        fuel_price=fuel_price,
        price_per_night=price_per_night,
        food_per_person_per_day=food_per_person_per_day,
        road_fees=road_fees,
        parking=parking,
        attractions_per_person=attractions_per_person,
        other_costs=other_costs,
        output_currency=output_currency
    )


def print_trip_result(result):
    # Display the trip summary.
    currency = result["currency"]

    print("\n========== TRIP SUMMARY ==========")

    print(f"Route: {result['departure']} - {result['destination']}")
    print(f"Distance: {result['distance_km']:.2f} km")
    print(f"People: {result['people']}")
    print(f"Currency: {currency}")
    print(f"Exchange rate date: {result['exchange_date']}")

    print("\n---------- COSTS ----------")

    for category, amount in result["costs"].items():
        original = result["original_costs"][category]

        print(
            f"{category}: {amount:.2f} {currency} "
            f"({original.amount:.2f} {original.currency})"
        )

    print(f"\nTotal cost: {result['total_cost']:.2f} {currency}")
    print(f"Total cost in PLN: {result['total_cost_pln']:.2f} PLN")
    print(f"Cost per person: {result['cost_per_person']:.2f} {currency}")
    print(f"Cost per day: {result['cost_per_day']:.2f} {currency}")

    print("\n---------- TIME ----------")

    print(f"Total trip time: {result['total_hours']:.2f} h")
    print(f"Travel time: {result['travel_hours']:.2f} h")
    print(f"Stay time: {result['stay_hours']:.2f} h")
    print(f"Stay efficiency: {result['stay_efficiency']:.2f}%")
    print(f"Cost per stay hour: {result['cost_per_stay_hour']:.2f} {currency}")


def main():
    print("Trip Estimator\n")

    try:
        initialize_database()

        trip = collect_trip_input()
        result = estimate_trip(trip)

        print_trip_result(result)

        trip_id = save_trip_scenario(trip, result)

        print(f"\nTrip saved successfully. ID: {trip_id}")

    except ValueError as e:
        print(f"Error: {e}")

    except sqlite3.Error as e:
        print(f"Database error: {e}")


if __name__ == "__main__":
    main()