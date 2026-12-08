def calculate_fuel_cost(distance_km, fuel_consumption, fuel_price):
    # Calculate the total fuel cost.
    if distance_km < 0 or fuel_consumption < 0 or fuel_price < 0:
        raise ValueError("Fuel parameters cannot be negative.")

    fuel_needed = (distance_km * fuel_consumption) / 100
    fuel_cost = fuel_needed * fuel_price
    return fuel_cost


def calculate_accommodation_cost(nights, price_per_night):
    # Calculate the total accommodation cost.
    if nights < 0 or price_per_night < 0:
        raise ValueError("Accommodation parameters cannot be negative.")

    accommodation_cost = price_per_night * nights
    return accommodation_cost


def calculate_total_cost(fuel_cost, accommodation_cost, other_costs):
    # Combine all travel expenses.
    if fuel_cost < 0 or accommodation_cost < 0 or other_costs < 0:
        raise ValueError("Travel costs cannot be negative.")

    total_cost = fuel_cost + accommodation_cost + other_costs
    return total_cost


def calculate_cost_per_person(total_cost, people):
    # Calculate the average trip cost per person.
    if people <= 0:
        raise ValueError("Number of people must be greater than zero.")

    if total_cost < 0:
        raise ValueError("Total cost cannot be negative.")

    cost_per_person = total_cost / people
    return cost_per_person


def calculate_cost_per_day(total_cost, days):
    # Calculate the average trip cost per day.
    if days <= 0:
        raise ValueError("Number of days must be greater than zero.")

    if total_cost < 0:
        raise ValueError("Total cost cannot be negative.")

    cost_per_day = total_cost / days
    return cost_per_day


def calculate_total_travel_time(duration_hours, round_trip):
    # Calculate travel time including the return journey if required.
    if duration_hours < 0:
        raise ValueError("Travel duration cannot be negative.")

    if round_trip:
        return duration_hours * 2

    return duration_hours


def calculate_stay_time(total_hours, travel_hours):
    # Calculate the remaining time at the destination.
    if total_hours <= 0:
        raise ValueError("Total hours must be greater than zero.")

    if travel_hours < 0 or travel_hours > total_hours:
        raise ValueError("Invalid travel duration.")

    stay_time = total_hours - travel_hours
    return stay_time


def calculate_stay_efficiency(stay_hours, total_hours):
    # Calculate the percentage of time spent at the destination.
    if total_hours <= 0:
        raise ValueError("Total hours must be greater than zero.")

    if stay_hours < 0 or stay_hours > total_hours:
        raise ValueError("Invalid stay duration.")

    stay_efficiency = (stay_hours / total_hours) * 100
    return stay_efficiency


def calculate_cost_per_stay_hour(total_cost, stay_hours):
    # Calculate the average cost per hour spent at the destination.
    if stay_hours <= 0:
        raise ValueError("Stay hours must be greater than zero.")

    if total_cost < 0:
        raise ValueError("Total cost cannot be negative.")

    cost_per_stay_hour = total_cost / stay_hours
    return cost_per_stay_hour

def calculate_time_adjusted_cost(total_cost, travel_hours, hourly_time_value):
    # Include the estimated value of time spent travelling.
    if total_cost < 0 or travel_hours < 0 or hourly_time_value < 0:
        raise ValueError("Parameters cannot be negative.")

    time_adjusted_cost = total_cost + travel_hours * hourly_time_value
    return time_adjusted_cost

def calculate_available_daily_budget(budget, fixed_costs, days):
    # Calculate the daily budget remaining after fixed expenses.
    if days <= 0:
        raise ValueError("Number of days must be greater than zero.")

    if budget < 0 or fixed_costs < 0:
        raise ValueError("Budget parameters cannot be negative.")

    if fixed_costs > budget:
        raise ValueError("Fixed costs exceed the available budget.")

    remaining_budget = budget - fixed_costs
    return remaining_budget / days

def convert_currency(amount, source_rate, target_rate):
    # Convert currencies using PLN as the intermediate currency.
    if amount < 0:
        raise ValueError("Amount cannot be negative.")

    if source_rate <= 0:
        raise ValueError("Source rate must be greater than zero.")

    if target_rate <= 0:
        raise ValueError("Target rate must be greater than zero.")

    converted_amount = (amount * source_rate) / target_rate
    return converted_amount