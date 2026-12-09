from dataclasses import dataclass
from math import isfinite

from src.routes import get_coordinates, get_route
from src.exchange_rates import (
    fetch_exchange_rates,
    transform_exchange_rates,
    get_exchange_rate
)
from src.calculator import (
    calculate_fuel_cost,
    calculate_accommodation_cost,
    calculate_total_cost,
    calculate_cost_per_person,
    calculate_cost_per_day,
    calculate_total_travel_time,
    calculate_stay_time,
    calculate_stay_efficiency,
    calculate_cost_per_stay_hour,
    convert_currency
)


@dataclass
class Money:
    amount: float
    currency: str

    def __post_init__(self):
        if not isfinite(self.amount) or self.amount < 0:
            raise ValueError("Amount must be finite and non-negative.")

        self.currency = self.currency.strip().upper()

        if len(self.currency) != 3 or not self.currency.isascii() or not self.currency.isalpha():
            raise ValueError("Invalid currency code.")


@dataclass
class TripInput:
    departure: str
    destination: str
    people: int
    days: float
    nights: int
    fuel_consumption: float
    fuel_price: Money
    price_per_night: Money
    food_per_person_per_day: Money
    road_fees: Money
    parking: Money
    attractions_per_person: Money
    other_costs: Money
    output_currency: str


def validate_trip(trip):
    # Validate the basic trip parameters.
    if not trip.departure.strip() or not trip.destination.strip():
        raise ValueError("Locations cannot be empty.")

    if trip.people <= 0:
        raise ValueError("Number of people must be greater than zero.")

    if not isfinite(trip.days) or trip.days <= 0:
        raise ValueError("Number of days must be finite and greater than zero.")

    if trip.nights < 0:
        raise ValueError("Number of nights cannot be negative.")

    if not isfinite(trip.fuel_consumption) or trip.fuel_consumption <= 0:
        raise ValueError("Fuel consumption must be finite and greater than zero.")


def estimate_trip(trip):
    validate_trip(trip)

    # Fetch locations and route information.
    departure = get_coordinates(trip.departure)
    destination = get_coordinates(trip.destination)

    if departure is None or destination is None:
        raise ValueError("Location not found.")

    route = get_route(
        departure["coordinates"],
        destination["coordinates"]
    )

    if route is None:
        raise ValueError("Route not found.")

    # Fetch the latest exchange rates.
    data = fetch_exchange_rates()

    if data is None:
        raise ValueError("Exchange rates unavailable.")

    df = transform_exchange_rates(data)

    return calculate_trip(trip, departure, destination, route, df)


def calculate_trip(trip, departure, destination, route, df):
    validate_trip(trip)

    output_currency = trip.output_currency.strip().upper()
    output_rate = get_exchange_rate(output_currency, df)

    # Calculate round trip distance and time.
    distance_km = route["distance_km"] * 2
    total_hours = trip.days * 24

    travel_hours = calculate_total_travel_time(
        route["duration_hours"], True
    )

    stay_hours = calculate_stay_time(total_hours, travel_hours)

    if stay_hours <= 0:
        raise ValueError("The trip must include time at the destination.")

    # Calculate costs in their original currencies.
    fuel_cost = calculate_fuel_cost(
        distance_km,
        trip.fuel_consumption,
        trip.fuel_price.amount
    )

    accommodation_cost = calculate_accommodation_cost(
        trip.nights,
        trip.price_per_night.amount
    )

    food_cost = (
            trip.food_per_person_per_day.amount
            * trip.people
            * trip.days
    )

    attractions_cost = trip.attractions_per_person.amount * trip.people

    original_costs = {
        "Fuel": Money(fuel_cost, trip.fuel_price.currency),
        "Accommodation": Money(
            accommodation_cost,
            trip.price_per_night.currency
        ),
        "Food": Money(food_cost, trip.food_per_person_per_day.currency),
        "Road fees": trip.road_fees,
        "Parking": trip.parking,
        "Attractions": Money(
            attractions_cost,
            trip.attractions_per_person.currency
        ),
        "Other": trip.other_costs
    }

    # Convert costs to PLN and the selected currency.
    costs = {}
    costs_pln = {}
    exchange_rates = {output_currency: output_rate}

    for category, money in original_costs.items():
        source_rate = get_exchange_rate(money.currency, df)
        exchange_rates[money.currency] = source_rate

        costs_pln[category] = convert_currency(
            money.amount, source_rate, 1.0
        )

        costs[category] = convert_currency(
            money.amount, source_rate, output_rate
        )

    # Calculate the trip performance indicators.
    total_cost = calculate_total_cost(*costs.values())
    total_cost_pln = calculate_total_cost(*costs_pln.values())
    cost_per_person = calculate_cost_per_person(total_cost, trip.people)
    cost_per_day = calculate_cost_per_day(total_cost, trip.days)
    stay_efficiency = calculate_stay_efficiency(stay_hours, total_hours)
    cost_per_stay_hour = calculate_cost_per_stay_hour(total_cost, stay_hours)

    return {
        "departure": departure["name"],
        "destination": destination["name"],
        "departure_location": departure,
        "destination_location": destination,
        "route": route,
        "distance_km": distance_km,
        "people": trip.people,
        "currency": output_currency,
        "original_costs": original_costs,
        "costs_pln": costs_pln,
        "costs": costs,
        "exchange_rates": exchange_rates,
        "exchange_date": df["date"].iloc[0],
        "total_cost": total_cost,
        "total_cost_pln": total_cost_pln,
        "cost_per_person": cost_per_person,
        "cost_per_day": cost_per_day,
        "total_hours": total_hours,
        "travel_hours": travel_hours,
        "stay_hours": stay_hours,
        "stay_efficiency": stay_efficiency,
        "cost_per_stay_hour": cost_per_stay_hour
    }